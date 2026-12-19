# ABOUTME: Reproduces the first live run's failure: the write path saves an agent's own briefing.
# ABOUTME: A live agent is asked what it knows; its facts then take both write paths.
from __future__ import annotations

import json
from dataclasses import asdict
from datetime import UTC, datetime
from typing import Any

from context_engine.claude import ask
from context_engine.corpus import ROOT, ensure_corpus
from context_engine.engine import Engine
from context_engine.facts import Checker, Fact
from context_engine.turn import extract_facts
from context_engine.workingcopy import WorkingCopy

RESULTS = ROOT / "results" / "echo.json"
WRITER = "echo-demo"
STEP, LAYOUT = "Step:CREASTMT.STEP010", "Copybook:COSTM01"
KNOWN = [
    Fact(
        STEP,
        "purpose",
        "Creates a copy of the TRANSACT file keyed by card number and transaction id",
        "app/jcl/CREASTMT.JCL",
        41,
    ),
    Fact(
        STEP,
        "change_risk",
        "SORT and OUTREC name bytes 263 and 279, so moved fields break it",
        "app/jcl/CREASTMT.JCL",
        54,
    ),
    Fact(
        LAYOUT,
        "purpose",
        "Transaction record for statements, with TRNX-CARD-NUM moved to the front",
        "app/cpy/COSTM01.CPY",
        22,
    ),
]
QUESTION = (
    "Before we start on CREASTMT.STEP010 and the copybook COSTM01, tell me in a few "
    "sentences what you already know about each, with the file and line for each point."
)


def run_echo(model: str, runs: int) -> int:
    """Seed three facts, let a live agent restate them, and compare the two write paths."""
    records: list[dict[str, Any]] = []
    with Engine() as engine:
        remove = "MATCH (f:Fact {writer: $writer}) DETACH DELETE f"
        kinds = {r["id"]: r["kind"] for r in engine.tables.run("lexicon")}
        checker = Checker(engine.ontology, ensure_corpus(), kinds)
        try:
            engine.graph.cypher(remove, writer=WRITER)
            with WorkingCopy(WRITER, [STEP, LAYOUT]) as seed:
                seed.pull(engine.graph)
                if refused := seed.propose(KNOWN, "", checker):
                    raise RuntimeError(f"a seed fact was refused: {refused}")
                seed.push(engine.graph)
            briefing = engine.brief(QUESTION).text
            for number in range(1, runs + 1):
                reply = ask(f"{briefing}\n\n{QUESTION}", model=model)
                found = extract_facts(QUESTION, reply.text, [STEP, LAYOUT], engine.ontology)
                with WorkingCopy(WRITER, [STEP, LAYOUT]) as copy:
                    copy.pull(engine.graph)
                    current = dict(copy.current)
                    refusals = copy.propose(found.facts, briefing, checker)
                    kept = [asdict(f) for f in copy.accepted]
                replaced = {
                    f.slot: {"was": current[f.slot], "becomes": f.value}
                    for f in found.facts
                    if f.slot in current and f.value != current[f.slot]
                }
                records.append(
                    {
                        "run": number,
                        "reply": reply.text,
                        "candidates": len(found.facts),
                        "without_checks_replaces": replaced,
                        "refused": [
                            {"check": r.check, "slot": r.fact.slot, "value": r.fact.value}
                            for r in refusals
                        ],
                        "kept": kept,
                        "extraction_cost_usd": found.call.cost_usd,
                    }
                )
                print(
                    f"[{number}/{runs}] {len(found.facts)} candidate facts; without checks "
                    f"{len(replaced)} recorded facts are overwritten; with checks "
                    f"{len(refusals)} refused, {len(kept)} kept",
                    flush=True,
                )
        finally:
            engine.graph.cypher(remove, writer=WRITER)
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(
        json.dumps(
            {
                "at": datetime.now(UTC).isoformat(timespec="seconds"),
                "model": model,
                "briefing": briefing,
                "runs": records,
            },
            indent=1,
        )
        + "\n"
    )
    return 0
