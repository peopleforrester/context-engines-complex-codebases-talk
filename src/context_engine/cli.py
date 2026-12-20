# ABOUTME: The `context-engine` command: load the stores, brief a request, answer a hook, check.
# ABOUTME: Each subcommand is one thing the talk or a reader does.
from __future__ import annotations

import argparse
import json
import sys

from context_engine.corpus import ensure_corpus
from context_engine.demo import ARMS, TASKS, hook_settings, run_demo
from context_engine.echo import run_echo
from context_engine.engine import Engine
from context_engine.extract import extract
from context_engine.lanes import run_lanes
from context_engine.measure import held_out
from context_engine.measure import main as measure
from context_engine.ontology import load_ontology
from context_engine.report import main as report
from context_engine.stores.graph import GraphStore
from context_engine.stores.tables import TableStore


def load() -> int:
    """Extract CardDemo and fill both stores."""
    print("1/4 fetching CardDemo at its pinned commit")
    root = ensure_corpus()
    print("2/4 extracting and checking against the ontology")
    extraction = extract(root)
    load_ontology().validate(extraction)
    print("3/4 loading the graph")
    with GraphStore() as graph:
        print(f"    {graph.load(extraction)}")
    print("4/4 loading tables, full-text and vectors (minutes the first time, then seconds)")
    with TableStore() as tables:
        print(f"    {tables.load(extraction, root)}")
    print(f"    {len(extraction.unresolved)} dynamic names could not be resolved and were left out")
    return 0


def brief(prompt: str, recent: list[str]) -> int:
    """Print the briefing for a request, with the route it took."""
    with Engine() as engine:
        briefing = engine.brief(prompt, recent)
    rules = ", ".join(f"{r.name} -> {r.store}" for r in briefing.route.rules) or "none"
    print(f"route: {rules}", file=sys.stderr)
    print(f"{briefing.tokens} tokens (estimated), {briefing.milliseconds:.0f} ms", file=sys.stderr)
    print(briefing.text or "(no briefing: nothing in the request matched a rule)")
    return 0


def check() -> int:
    """Check the install end to end and print PASS or FAIL for each part."""
    failed = False

    def report(name: str, passed: bool, detail: str) -> None:
        nonlocal failed
        failed |= not passed
        print(f"{'PASS' if passed else 'FAIL'}  {name}: {detail}")

    with GraphStore() as graph, TableStore() as tables:
        nodes = graph.cypher("MATCH (a:Artifact) RETURN count(a) AS n")[0]["n"]
        report("graph loaded", nodes > 400, f"{nodes} artifacts")
        rows = tables.run("count_by_kind", kind="Program")[0]["total"]
        report("tables loaded", rows == 44, f"{rows} programs")
        report("vector search", bool(tables.search_meaning("interest", 1)), "one passage found")
    with Engine() as engine:
        text = engine.brief("Widen TRAN-MERCHANT-ZIP in CVTRA05Y").text
    report("third-level dependent", "CREASTMT.JCL:53" in text, "app/jcl/CREASTMT.JCL:53 is briefed")
    return int(failed)


def main() -> int:
    parser = argparse.ArgumentParser(prog="context-engine", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("load", help="extract CardDemo and fill the stores")
    commands.add_parser("check", help="check the install, PASS or FAIL per part")
    hook_parser = commands.add_parser("hook", help="answer one Claude Code hook event from stdin")
    hook_parser.add_argument(
        "--facts-only", action="store_true", help="state facts, not what to do with them"
    )
    asking = commands.add_parser("brief", help="print the briefing for a request")
    asking.add_argument("prompt")
    asking.add_argument("--recent", action="append", default=[], help="an earlier message")
    hooks = commands.add_parser("settings", help="print Claude Code settings with the hooks")
    hooks.add_argument("--read-only", action="store_true", help="brief only; record nothing")
    demo = commands.add_parser("demo", help="the same change with and without the engine")
    demo.add_argument("--model", default="sonnet")
    demo.add_argument("--task", choices=sorted(TASKS), default="short")
    demo.add_argument("--runs", type=int, default=3)
    demo.add_argument(
        "--arms", nargs="+", choices=ARMS, default=["plain", "engine"], help="which arms to run"
    )
    lanes = commands.add_parser("lanes", help="the same change split among sub-agents")
    lanes.add_argument("--model", default="sonnet")
    lanes.add_argument("--keep-facts", action="store_true", help="leave the facts in the graph")
    echo = commands.add_parser("echo", help="an agent restates its briefing; see what is saved")
    echo.add_argument("--model", default="sonnet")
    echo.add_argument("--runs", type=int, default=3)
    scoring = commands.add_parser("measure", help="score each store alone and the engine")
    scoring.add_argument(
        "--held-out", action="store_true", help="score the held-out questions, once"
    )
    commands.add_parser("report", help="rewrite the tables in docs/measurement.md from results/")
    args = parser.parse_args()
    if args.command == "settings":
        print(json.dumps(hook_settings(write=not args.read_only), indent=2))
        return 0
    if args.command == "lanes":
        return run_lanes(args.model, args.keep_facts)
    if args.command == "echo":
        return run_echo(args.model, args.runs)
    if args.command == "report":
        return report()
    if args.command == "measure":
        return held_out() if args.held_out else measure()
    if args.command == "demo":
        return run_demo(args.model, args.task, args.runs, args.arms)
    if args.command == "load":
        return load()
    if args.command == "check":
        return check()
    if args.command == "hook":
        from context_engine.hooks import main as hook

        hook(advice=not args.facts_only)
        return 0
    return brief(args.prompt, args.recent)


if __name__ == "__main__":
    sys.exit(main())
