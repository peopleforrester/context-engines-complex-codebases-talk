# ABOUTME: The demo: the same agent makes the same change with and without the engine.
# ABOUTME: Each run works in a fresh copy of CardDemo and is graded from its files alone.
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import yaml

from context_engine.claude import ClaudeError, ask
from context_engine.corpus import ROOT, ensure_corpus
from context_engine.grader import Grade, grade, grade_release, grade_unseen

RELEASE = (
    "Make these four record changes for the next release. Keep every record at its current length "
    "by shortening its trailing FILLER.\n"
    "1. Widen TRAN-MERCHANT-ZIP in app/cpy/CVTRA05Y.cpy from 10 to 15 characters.\n"
    "2. Add XREF-STATUS-CD PIC X(01) right after XREF-CARD-NUM in app/cpy/CVACT03Y.cpy.\n"
    "3. Widen TRANCAT-CD in app/cpy/CVTRA01Y.cpy from 4 to 6 digits.\n"
    "4. Add CARD-BRAND-CD PIC X(02) right after CARD-NUM in app/cpy/CVACT02Y.cpy."
)
THOROUGH = (
    "Make every other change the repository needs so that nothing that reads or sorts these "
    "records breaks. When you are done, list each file you changed and why, and anything you "
    "checked and left alone."
)
# The request as its independent writer typed it. Its last line asks for the dependents as
# well, so the short wording leaves that line out.
ASKED = yaml.safe_load((ROOT / "measure" / "unseen-change.yaml").read_text())["request"].strip()
UNSEEN = ASKED.rpartition("\n\n")[0]
TASKS = {
    "short": "Widen TRAN-MERCHANT-ZIP in app/cpy/CVTRA05Y.cpy from 10 to 15 characters. Keep the "
    "record at 350 bytes.",
    "thorough": "Widen TRAN-MERCHANT-ZIP from PIC X(10) to PIC X(15) in app/cpy/CVTRA05Y.cpy. "
    f"Keep the record 350 bytes long by shortening the trailing FILLER. {THOROUGH}",
    "release": RELEASE,
    "releasethorough": f"{RELEASE}\n\n{THOROUGH}",
    "unseen": UNSEEN,
    "unseenasked": ASKED,
}
GRADERS: dict[str, Callable[[Path], Grade]] = {
    "short": grade,
    "thorough": grade,
    "release": grade_release,
    "releasethorough": grade_release,
    "unseen": grade_unseen,
    "unseenasked": grade_unseen,
}
TOOLS = "Read,Grep,Glob,Edit"
# facts: the briefing without the rule's advice on what to do with it.
ARMS = ("plain", "facts", "engine")
RESULTS = ROOT / "results" / "demo"


def hook_settings(write: bool = True, advice: bool = True) -> dict[str, Any]:
    """Claude Code settings that attach the engine's hooks.

    Args:
        write: Also attach the hooks that record facts after each turn.
        advice: Let a briefing say what to do with its facts.
    """
    command = f"uv run --quiet --project '{ROOT}' context-engine hook"
    command += "" if advice else " --facts-only"

    def hook(timeout: int) -> list[dict[str, Any]]:
        return [{"hooks": [{"type": "command", "command": command, "timeout": timeout}]}]

    events = {"UserPromptSubmit": hook(30), "SubagentStart": hook(30)}
    if write:
        events |= {"Stop": hook(180), "SubagentStop": hook(180)}
    return {"hooks": events}


@contextmanager
def fresh_copy(name: str) -> Iterator[Path]:
    """A throwaway copy of CardDemo's code, removed afterwards."""
    folder = ROOT / "data" / "runs" / f"{name}-{uuid4().hex[:8]}"
    ignore = shutil.ignore_patterns(".git", "data", "diagrams")
    shutil.copytree(ensure_corpus(), folder, ignore=ignore)
    try:
        yield folder
    finally:
        shutil.rmtree(folder)


def patch_of(folder: Path) -> str:
    """The run's changes as a unified diff against the pinned commit."""
    blocks = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        name = path.relative_to(folder)
        original = ensure_corpus() / name
        if original.is_file() and original.read_bytes() == path.read_bytes():
            continue
        done = subprocess.run(
            [
                "diff",
                "-u",
                "--label",
                f"a/{name}",
                "--label",
                f"b/{name}",
                str(original) if original.is_file() else "/dev/null",
                str(path),
            ],
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        )
        if done.returncode != 1:
            raise RuntimeError(f"diff failed on {name}: {done.stderr}")
        blocks.append(done.stdout)
    return "".join(blocks)


def run_once(arm: str, model: str, task: str, number: int) -> dict[str, Any]:
    """One agent, one arm, one fresh copy: returns the graded record."""
    extra = ["--permission-mode", "acceptEdits"]
    if arm != "plain":
        settings = hook_settings(write=False, advice=arm == "engine")
        extra += ["--settings", json.dumps(settings)]
    with fresh_copy(arm) as folder:
        reply = ask(
            TASKS[task],
            model=model,
            tools=TOOLS,
            cwd=folder,
            timeout=1800,
            extra=tuple(extra),
            nested=False,
        )
        result = GRADERS[task](folder)
        patch = patch_of(folder)
    return {
        "arm": arm,
        "task": task,
        "asked": TASKS[task],
        "model": reply.model,
        "run": number,
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "change_made": result.change_made,
        "caught": result.caught,
        "of": len(result.dependents),
        "caught_or_named": sum(
            c.passed or Path(c.file).stem in reply.text for c in result.dependents
        ),
        "passed": result.passed,
        "dependents": [asdict(c) for c in result.dependents],
        "cost_usd": reply.cost_usd,
        "seconds": round(reply.milliseconds / 1000),
        "turns": reply.turns,
        "input_tokens": reply.input_tokens,
        "output_tokens": reply.output_tokens,
        "final_message": reply.text,
        "patch": patch,
    }


def run_demo(
    model: str, task: str, runs: int, arms: Iterable[str] = ("plain", "engine"), workers: int = 3
) -> int:
    """Run the arms and save every record under results/demo/."""
    RESULTS.mkdir(parents=True, exist_ok=True)
    jobs = [(arm, model, task, n) for n in range(1, runs + 1) for arm in arms]
    failed = 0
    with ThreadPoolExecutor(workers) as pool:
        pending = {pool.submit(run_once, *job): job for job in jobs}
        for done, future in enumerate(as_completed(pending), 1):
            arm, _, _, number = pending[future]
            try:
                record = future.result()
            except (ClaudeError, subprocess.TimeoutExpired) as exc:
                failed += 1
                print(
                    f"[{done}/{len(jobs)}] {arm} run {number}: did not finish: {exc}",
                    file=sys.stderr,
                )
                continue
            path = RESULTS / f"{model}-{task}-{arm}-{number}.json"
            path.write_text(json.dumps(record, indent=1) + "\n")
            print(
                f"[{done}/{len(jobs)}] {arm} run {number}: fixed {record['caught']} of "
                f"{record['of']} dependents, fixed or named {record['caught_or_named']}, "
                f"{record['seconds']} s, ${record['cost_usd']:.3f}",
                flush=True,
            )
    return int(failed > 0)
