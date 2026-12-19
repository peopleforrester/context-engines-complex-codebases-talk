# ABOUTME: Splits one change among sub-agents, each with its own files and its own working copy.
# ABOUTME: Facts return to the center only after the checks; edits go to one shared checkout.
from __future__ import annotations

import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from context_engine.claude import ask
from context_engine.corpus import ROOT, ensure_corpus
from context_engine.demo import TASKS, fresh_copy, patch_of
from context_engine.engine import Engine
from context_engine.facts import Checker, Fact, Refusal
from context_engine.grader import grade
from context_engine.stores.graph import GraphStore
from context_engine.turn import extract_facts
from context_engine.workingcopy import WorkingCopy

RESULTS = ROOT / "results" / "lanes"
FORGET = "MATCH (f:Fact) WHERE f.writer STARTS WITH 'lane-' DETACH DELETE f"
WORKER = """You are one of several agents making the same change. You own only these files: \
{files}. Other agents own the rest, so edit nothing else.

The change: {task}
In app/cpy/CVTRA05Y.cpy the widening itself is another agent's job: {first}. Work out what your \
files need once it is done, make those edits, then report in a few sentences what you changed and \
why, citing file:line for each point."""


@dataclass(frozen=True)
class Lane:
    """The artifacts one agent may write about and the files it may edit."""

    name: str
    artifacts: tuple[str, ...]
    files: tuple[str, ...]


def plan(engine: Engine, copybook: str, from_byte: int, field: str) -> list[Lane]:
    """One lane per file the change reaches, plus one for the copybook itself."""
    rows: dict[str, set[str]] = defaultdict(set)
    for row in engine.graph.run("layout_impact", copybook=copybook, from_byte=from_byte):
        rows[row["file"]].add(f"{row['holder_kind']}:{row['holder']}")
    second = {r["copybook"] for r in engine.graph.run("reshaped_layouts", copybook=copybook)}
    moved = {
        r["target"].split(".")[0]
        for r in engine.graph.run("field_moves", copybook=copybook, field=f"{copybook}.{field}")
    }
    books = [copybook, *sorted(second), *sorted(moved)]
    for book in books:
        about = engine.graph.run("about", id=f"Copybook:{book}")[0]
        # Screen copybooks are generated from the maps, so no agent edits them by hand.
        if "/cpy-bms/" not in about["file"]:
            rows[about["file"]].add(f"Copybook:{book}")
    # A second layout must match the sort that builds it, so one agent owns both files.
    for row in engine.graph.run("reshaped_layouts", copybook=copybook):
        sort_file = engine.graph.run("about", id=f"Step:{row['step']}")[0]["file"]
        layout_file = engine.graph.run("about", id=f"Copybook:{row['copybook']}")[0]["file"]
        if layout_file in rows and sort_file in rows:
            rows[sort_file] |= rows.pop(layout_file) | {f"file:{layout_file}"}
    lanes = []
    for file, owned in sorted(rows.items()):
        extra = sorted(a.removeprefix("file:") for a in owned if a.startswith("file:"))
        artifacts = tuple(sorted(a for a in owned if not a.startswith("file:")))
        lanes.append(Lane(Path(file).name, artifacts, (file, *extra)))
    return lanes


def lane_briefing(copy: WorkingCopy, lane: Lane, copybook: str, from_byte: int) -> str:
    """What this agent needs to know, read from its own working copy."""
    lines = [f"Facts from the dependency graph for {', '.join(lane.files)}:"]
    for row in copy.run("layout_impact", copybook=copybook, from_byte=from_byte):
        if f"{row['holder_kind']}:{row['holder']}" in lane.artifacts:
            lines.append(
                f"- {row['file']}:{row['line']} `{row['text']}` uses bytes {row['start']} to "
                f"{row['start'] + row['length'] - 1} of {copybook} records"
            )
    for row in copy.run("reshaped_layouts", copybook=copybook):
        if f"Copybook:{row['copybook']}" in lane.artifacts:
            lines.append(
                f"- {row['copybook']} lays out the records {row['step']} builds from {copybook}"
            )
    for row in copy.run("facts_about", ids=list(lane.artifacts)):
        lines.append(f"- recorded: {row['subject']} {row['attribute']}: {row['value']}")
    return "\n".join(lines) if len(lines) > 1 else ""


def changed_files(lane: Lane, folder: Path) -> list[str]:
    """The lane's files that differ from the pinned commit."""
    return [
        name
        for name in lane.files
        if (folder / name).read_bytes() != (ensure_corpus() / name).read_bytes()
    ]


def withheld(facts: list[Fact], changed: list[str]) -> list[Refusal]:
    """Every fact, refused, when the agent that reports them changed none of its files."""
    if changed:
        return []
    return [Refusal(f, "edit", "the agent's files are unchanged") for f in facts]


def work(lane: Lane, folder: Path, model: str, checker: Checker, kinds: Engine) -> dict[str, Any]:
    """Run one agent: pull its lane, brief it, let it edit, check its facts, push them."""
    with GraphStore() as graph, WorkingCopy(f"lane-{lane.name}", list(lane.artifacts)) as copy:
        size = copy.pull(graph)
        briefing = lane_briefing(copy, lane, "CVTRA05Y", 253)
        owns_change = "app/cpy/CVTRA05Y.cpy" in lane.files
        prompt = WORKER.format(
            files=", ".join(lane.files),
            task=TASKS["thorough"].split(" When you are done")[0],
            first="yours, so do make it" if owns_change else "assume it is done",
        )
        reply = ask(
            f"{briefing}\n\n{prompt}",
            model=model,
            tools="Read,Grep,Glob,Edit",
            cwd=folder,
            timeout=900,
            extra=("--permission-mode", "acceptEdits"),
        )
        found = extract_facts(prompt, reply.text, list(lane.artifacts), kinds.ontology)
        changed = changed_files(lane, folder)
        refusals = withheld(found.facts, changed) or copy.propose(found.facts, briefing, checker)
        pushed = copy.push(graph)
        memory = copy.local.memory_usage().used
    return {
        "lane": lane.name,
        "files": lane.files,
        "changed": changed,
        "pulled": size,
        "working_copy_bytes": memory,
        "briefing": briefing,
        "report": reply.text,
        "proposed": [asdict(f) for f in found.facts],
        "written": pushed.written,
        "conflicts": pushed.conflicts,
        "refused": [{"check": r.check, "reason": r.reason, **asdict(r.fact)} for r in refusals],
        "cost_usd": reply.cost_usd,
        "extraction_cost_usd": found.call.cost_usd,
        "seconds": round(reply.milliseconds / 1000),
    }


def run_lanes(model: str, keep_facts: bool = False, workers: int = 4) -> int:
    """Plan the demo change, run one agent per lane at the same time, grade the result.

    The facts leave the central graph afterwards unless `keep_facts` is set; the result file has
    them all.
    """
    with Engine() as engine, fresh_copy("lanes") as folder:
        lanes = plan(engine, "CVTRA05Y", 253, "TRAN-MERCHANT-ZIP")
        engine.graph.cypher(FORGET)
        kinds = {r["id"]: r["kind"] for r in engine.tables.run("lexicon")}
        # Evidence is read from the agents' checkout, where the cited lines now live.
        checker = Checker(engine.ontology, folder, kinds)
        print(f"{len(lanes)} lanes over {ensure_corpus().name}, {workers} at a time", flush=True)
        records = []
        with ThreadPoolExecutor(workers) as pool:
            jobs = [pool.submit(work, lane, folder, model, checker, engine) for lane in lanes]
            for i, job in enumerate(jobs, 1):
                record = job.result()
                records.append(record)
                print(
                    f"[{i}/{len(lanes)}] {record['lane']}: {record['pulled']['artifacts']} "
                    f"artifacts pulled, {len(record['written'])} facts written, "
                    f"{len(record['refused'])} refused, {record['seconds']} s"
                    + ("" if record["changed"] else "; NO FILE CHANGED, facts withheld"),
                    flush=True,
                )
        if not keep_facts:
            engine.graph.cypher(FORGET)
        result = grade(folder)
        patch = patch_of(folder)
        edited = {line[6:].strip() for line in patch.splitlines() if line.startswith("+++ b/")}
    outside = sorted(edited - {f for lane in lanes for f in lane.files})
    RESULTS.mkdir(parents=True, exist_ok=True)
    summary = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "model": model,
        "caught": result.caught,
        "of": len(result.dependents),
        "passed": result.passed,
        "edited_outside_lanes": outside,
        "lanes_without_an_edit": [r["lane"] for r in records if not r["changed"]],
        "cost_usd": round(sum(r["cost_usd"] + r["extraction_cost_usd"] for r in records), 4),
        "dependents": [asdict(c) for c in result.dependents],
        "lanes": records,
        "patch": patch,
    }
    (RESULTS / f"{model}.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(
        f"fixed {result.caught} of {len(result.dependents)} dependents, "
        f"{len(outside)} edits outside a lane, ${summary['cost_usd']:.2f}"
    )
    return int(not result.passed)
