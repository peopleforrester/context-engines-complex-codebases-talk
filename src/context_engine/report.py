# ABOUTME: Turns the files under results/ into the tables docs/measurement.md shows.
# ABOUTME: `context-engine report` rewrites them in place, so the page cannot drift from the runs.
from __future__ import annotations

import json
import re
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

from context_engine.corpus import ROOT
from context_engine.measure import table

RESULTS = ROOT / "results"
PAGE = ROOT / "docs" / "measurement.md"
MODELS = ("haiku", "sonnet", "opus")
# The briefing's versions: what changed in each is listed in docs/measurement.md.
ARMS = {
    "plain": "no",
    "facts": "facts only",
    "v1": "version 1",
    "v2": "version 2",
    "engine": "version 3",
}


def _read(path: Path) -> Any:
    return json.loads(path.read_text())


def _grid(rows: list[list[str]]) -> str:
    rows = [rows[0], ["---"] * len(rows[0]), *rows[1:]]
    return "\n".join("| " + " | ".join(r) + " |" for r in rows)


def _span(values: list[float], form: str) -> str:
    """The median, with the range when the runs differ."""
    low, mid, high = (f"{v:{form}}" for v in (min(values), statistics.median(values), max(values)))
    return mid if low == high else f"{mid} ({low} to {high})"


def demo_table(tasks: dict[str, str], total: int) -> str:
    """One row per wording, model and arm: medians over the runs, with ranges.

    Args:
        tasks: Task names, each with the wording the page shows for it.
        total: How many dependents the change has.
    """
    runs: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for path in sorted((RESULTS / "demo").glob("*.json")):
        model, task, arm, _ = path.stem.split("-")
        runs[task, model, arm].append(_read(path))
    rows = [
        ["Wording", "Model", "Engine", "Runs", f"Fixed, of {total}", f"Fixed or named, of {total}",
         f"Runs with all {total} fixed", f"Runs with all {total} fixed or named",
         "Turns", "Seconds", "Cost, $"]
    ]  # fmt: skip
    for task, wording in tasks.items():
        for model in MODELS:
            for arm, shown in ARMS.items():
                found = runs[task, model, arm]
                if not found:
                    continue
                fixed = sum(r["caught"] == r["of"] for r in found)
                named = sum(r["caught_or_named"] == r["of"] for r in found)
                rows.append([
                    wording, model, shown, str(len(found)),
                    _span([r["caught"] for r in found], ".0f"),
                    _span([r["caught_or_named"] for r in found], ".0f"),
                    f"{fixed} of {len(found)}", f"{named} of {len(found)}",
                    _span([r["turns"] for r in found], ".0f"),
                    _span([r["seconds"] for r in found], ".0f"),
                    _span([r["cost_usd"] for r in found], ".3f"),
                ])  # fmt: skip
    return _grid(rows)


def echo_table() -> str:
    """Recorded facts lost per live reply, for each version of the write path."""
    rows = [["Write path", "Live replies", "Recorded facts overwritten by a restatement"]]
    first, second = _read(RESULTS / "echo-line-by-line.json"), _read(RESULTS / "echo.json")
    every = [*first["runs"], *second["runs"]]
    lost = sum(len(r["without_checks_replaces"]) for r in every)
    rows.append(["No checks", str(len(every)), f"{lost} of {3 * len(every)}"])
    for name, record in (
        ("Echo check, one briefing line at a time", first),
        ("Echo check, all lines about the subject together", second),
    ):
        runs = record["runs"]
        kept = sum(len(r["kept"]) for r in runs)
        rows.append([name, str(len(runs)), f"{kept} of {3 * len(runs)}"])
    return _grid(rows)


def lanes_table() -> str:
    """One row per model for the change split among sub-agents."""
    rows = [["Model", "Sub-agents", "Fixed, of 11", "Edits outside a lane",
             "Facts written", "Facts refused", "Largest working copy, bytes",
             "Cost, $"]]  # fmt: skip
    for path in sorted((RESULTS / "lanes").glob("*.json")):
        r = _read(path)
        lanes = r["lanes"]
        rows.append([
            path.stem, str(len(lanes)), str(r["caught"]), str(len(r["edited_outside_lanes"])),
            str(sum(len(x["written"]) for x in lanes)), str(sum(len(x["refused"]) for x in lanes)),
            f"{max(x['working_copy_bytes'] for x in lanes):,}", f"{r['cost_usd']:.2f}",
        ])  # fmt: skip
    return _grid(rows)


def tables() -> dict[str, str]:
    """Every generated table, by the marker name the page uses."""
    retrieval = _read(RESULTS / "retrieval.json")
    return {
        "stores": table("Arm", retrieval["stores"]),
        "ontology": table("Graph with", retrieval["ontology"]),
        "heldout": table("Arm", _read(RESULTS / "heldout.json")["stores"]),
        "heldout2": table("Arm", _read(RESULTS / "heldout-2.json")["stores"]),
        "unseen": demo_table({"unseen": "short", "unseenasked": "as written"}, 11),
        "demo": demo_table({"short": "short", "thorough": "thorough"}, 11),
        "release": demo_table({"release": "short", "releasethorough": "thorough"}, 18),
        "echo": echo_table(),
        "lanes": lanes_table(),
    }


def fill_page(text: str) -> str:
    """Put each table between its `<!-- table:name -->` and `<!-- end -->` markers."""
    for name, content in tables().items():
        parts = re.split(rf"(<!-- table:{name} -->\n)(?:[^<]*\n)??(<!-- end -->)", text)
        if len(parts) != 4:
            raise ValueError(f"{PAGE.name} needs exactly one table:{name} marker")
        before, start, end, after = parts
        text = f"{before}{start}{content}\n{end}{after}"
    return text


def main() -> int:
    """Rewrite the tables in docs/measurement.md from results/."""
    PAGE.write_text(fill_page(PAGE.read_text()))
    print(f"wrote the tables in {PAGE.relative_to(ROOT)}")
    return 0
