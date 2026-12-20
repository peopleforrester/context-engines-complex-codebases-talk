# ABOUTME: Measures what each store brings: every question, each store alone and the engine.
# ABOUTME: Also reruns the engine with a narrow ontology and with none.
from __future__ import annotations

import json
import re
import statistics
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from context_engine.corpus import COMMIT, ROOT, ensure_corpus
from context_engine.engine import Engine, estimate_tokens, passages
from context_engine.extract import Extraction, extract
from context_engine.ontology import NARROW, load_ontology
from context_engine.stores.graph import GraphStore

QUESTIONS = ROOT / "measure" / "questions.yaml"
HELD_OUT = ROOT / "measure" / "heldout-2.yaml"
RESULTS = ROOT / "results"
TYPES = ("files", "chain", "lookup", "meaning", "aggregate", "unanswerable")
REPEATS = 5


@dataclass(frozen=True)
class Question:
    id: str
    type: str
    ask: str
    needs: tuple[str, ...]


@dataclass(frozen=True)
class Score:
    """One question on one arm. `share` is the part of the needed items the context holds."""

    question: str
    type: str
    share: float
    tokens: int
    milliseconds: float
    missing: tuple[str, ...]


def load_questions(path: Path = QUESTIONS) -> list[Question]:
    rows = yaml.safe_load(path.read_text())["questions"]
    return [Question(r["id"], r["type"], r["ask"], tuple(r["needs"])) for r in rows]


def holds(need: str, context: str) -> bool:
    """Whether the context contains the needed item as a whole word."""
    return any(
        re.search(rf"(?<![A-Za-z0-9]){re.escape(form)}(?![A-Za-z0-9])", context, re.I)
        for form in need.split("|")
    )


def score(question: Question, context: str, milliseconds: float) -> Score:
    """Share of needed items present; an unanswerable question needs an empty context."""
    missing = tuple(n for n in question.needs if not holds(n, context))
    share = 1 - len(missing) / len(question.needs) if question.needs else float(not context)
    return Score(question.id, question.type, share, estimate_tokens(context), milliseconds, missing)


def fill(lines: list[str], budget: int) -> str:
    """As many whole results as fit the same budget the engine gets."""
    out: list[str] = []
    for line in lines:
        if estimate_tokens("\n".join([*out, line])) > budget:
            break
        out.append(line)
    return "\n".join(out)


def search_only(engine: Engine, ask: str) -> str:
    """A search box at its best: exact matches for code-like names, then ranked passages."""
    route = engine.router.route(ask)
    names = [*route.literals, *(e.words for e in route.entities)]
    exact = [
        f"- {r['file']}:{r['line']} `{r['text'].strip()}`"
        for name in names[:3]
        for r in engine.tables.run("search_literal", literal=name, limit=15)
    ]
    ranked = passages(engine.tables.run("search_words", text=ask, limit=12))
    return fill([*exact, *ranked], engine.router.budget_tokens)


def vector_only(engine: Engine, ask: str) -> str:
    return fill(passages(engine.tables.search_meaning(ask, 12)), engine.router.budget_tokens)


def untyped_graph(engine: Engine, ask: str) -> str:
    """The graph without an ontology: name matching, then whatever lies nearby."""
    ids = [e.id for e in engine.router.link(ask)]
    rows = engine.graph.run("neighborhood", ids=ids) if ids else []
    return fill(
        [f"- {r['source']} {r['relation']} {r['target']} ({r['file']}:{r['line']})" for r in rows],
        engine.router.budget_tokens,
    )


def ask_all(questions: list[Question], answer: Callable[[str], str], label: str) -> list[Score]:
    """Run every question, timing each as the median of several repeats."""
    out = []
    for i, question in enumerate(questions, 1):
        print(
            f"\r  {label}: {i}/{len(questions)} ({100 * i // len(questions)}%)",
            end="" if i < len(questions) else "\n",
            flush=True,
        )
        times, context = [], ""
        for _ in range(REPEATS):
            started = time.perf_counter()
            context = answer(question.ask)
            times.append((time.perf_counter() - started) * 1000)
        out.append(score(question, context, statistics.median(times)))
    return out


def summarize(scores: list[Score]) -> dict[str, Any]:
    """Mean share by question type, with tokens and time over all questions."""
    by_type = {
        t: round(statistics.mean(s.share for s in scores if s.type == t), 2)
        for t in TYPES
        if any(s.type == t for s in scores)
    }
    return {
        **by_type,
        "all": round(statistics.mean(s.share for s in scores), 2),
        "mean_tokens": round(statistics.mean(s.tokens for s in scores)),
        "median_ms": round(statistics.median(s.milliseconds for s in scores)),
        "missing": {s.question: list(s.missing) for s in scores if s.missing},
        "answered_the_unanswerable": [
            s.question for s in scores if s.type == "unanswerable" and not s.share
        ],
    }


def measure_stores(questions: list[Question]) -> dict[str, Any]:
    """Each store alone and the full engine, with the same budget for all."""
    results = {}
    with Engine(allowed={"graph"}) as e:
        e.brief("How is interest worked out?")
        results["graph alone"] = summarize(
            ask_all(questions, lambda q: e.brief(q).text, "graph alone")
        )
    with Engine(allowed={"sql"}, chains="sql") as e:
        results["SQL alone"] = summarize(ask_all(questions, lambda q: e.brief(q).text, "SQL alone"))
    with Engine() as e:
        e.tables.search_meaning("load the model before timing", 1)
        results["search alone"] = summarize(
            ask_all(questions, lambda q: search_only(e, q), "search alone")
        )
        results["vectors alone"] = summarize(
            ask_all(questions, lambda q: vector_only(e, q), "vectors alone")
        )
        results["engine"] = summarize(ask_all(questions, lambda q: e.brief(q).text, "engine"))
    return results


def measure_ontology(questions: list[Question], extraction: Extraction) -> dict[str, Any]:
    """The graph side of the engine with the full ontology, a narrow one, and none.

    The narrow run reloads the central graph with the part of the code the narrow ontology can
    express, then restores it.
    """
    structural = [q for q in questions if q.type in ("chain", "lookup")]
    results = {}
    with Engine(allowed={"graph"}) as e:
        results["full ontology"] = summarize(
            ask_all(structural, lambda q: e.brief(q).text, "full ontology")
        )
        results["no ontology"] = summarize(
            ask_all(structural, lambda q: untyped_graph(e, q), "no ontology")
        )
    narrow = load_ontology(NARROW)
    with GraphStore() as graph:
        try:
            graph.load(narrow.restrict(extraction))
            with Engine(narrow, allowed={"graph"}) as e:
                results["narrow ontology"] = summarize(
                    ask_all(structural, lambda q: e.brief(q).text, "narrow ontology")
                )
        finally:
            graph.load(extraction)
    return results


def calibrate() -> dict[str, list[float]]:
    """Best vector score for each calibration question, answerable and not."""
    sets = yaml.safe_load(QUESTIONS.read_text())["calibration"]
    with Engine() as e:
        return {
            name: sorted(round(e.tables.search_meaning(q, 1)[0]["score"], 3) for q in asks)
            for name, asks in sets.items()
        }


def table(title: str, results: dict[str, Any]) -> str:
    """Results as a Markdown table."""
    columns = [t for t in TYPES if t in next(iter(results.values()))]
    head = [title, *columns, "all", "tokens", "median ms"]
    rows = [
        [
            name,
            *(f"{r[c]:.2f}" for c in columns),
            f"{r['all']:.2f}",
            str(r["mean_tokens"]),
            str(r["median_ms"]),
        ]
        for name, r in results.items()
    ]
    return "\n".join(["| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head), *rows]])


def held_out() -> int:
    """Score the held-out questions once; a saved score is never replaced."""
    path = RESULTS / f"{HELD_OUT.stem}.json"
    if path.exists():
        raise FileExistsError(f"{path} holds the first score, which is the one reported")
    questions = load_questions(HELD_OUT)
    stores = measure_stores(questions)
    record = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "carddemo": COMMIT,
        "questions": len(questions),
        "stores": stores,
    }
    path.write_text(json.dumps(record, indent=1) + "\n")
    print(table("Arm", stores))
    return 0


def main() -> int:
    """Run everything, save results/retrieval.json and print the tables."""
    questions = load_questions()
    stores = measure_stores(questions)
    ontology = measure_ontology(questions, extract(ensure_corpus()))
    record = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "carddemo": COMMIT,
        "questions": len(questions),
        "calibration": calibrate(),
        "stores": stores,
        "ontology": ontology,
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "retrieval.json").write_text(json.dumps(record, indent=1) + "\n")
    print("\n" + table("Arm", stores) + "\n\n" + table("Graph with", ontology))
    print(f"\nSaved {(RESULTS / 'retrieval.json').relative_to(ROOT)}")
    return 0
