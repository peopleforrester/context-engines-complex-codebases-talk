# ABOUTME: The Claude Code hooks: read before each prompt, write after each turn.
# ABOUTME: The same pair serves sub-agents through SubagentStart and SubagentStop.
from __future__ import annotations

import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from context_engine.claude import NESTED
from context_engine.corpus import ROOT, ensure_corpus
from context_engine.engine import Engine
from context_engine.facts import Checker
from context_engine.turn import extract_facts
from context_engine.workingcopy import WorkingCopy

Event = dict[str, Any]
RECENT_MESSAGES = 6
MAX_SUBJECTS = 40


def state_dir() -> Path:
    folder = Path(os.environ.get("CONTEXT_ENGINE_STATE", ROOT / "data" / "sessions"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _log(record: dict[str, Any]) -> None:
    with (state_dir() / "log.jsonl").open("a") as out:
        out.write(
            json.dumps({"at": datetime.now(UTC).isoformat(timespec="seconds"), **record}) + "\n"
        )


def recent_messages(transcript: Path) -> list[str]:
    """Text of the last few user and assistant messages, oldest first."""
    if not transcript.is_file():
        return []
    out: list[str] = []
    for row in transcript.read_text(errors="replace").splitlines():
        entry = json.loads(row)
        if entry.get("type") not in ("user", "assistant"):
            continue
        content = entry.get("message", {}).get("content", "")
        parts = (
            [content]
            if isinstance(content, str)
            else [p["text"] for p in content if p.get("type") == "text"]
        )
        if text := "\n".join(p for p in parts if p.strip()):
            out.append(text)
    return out[-RECENT_MESSAGES:]


def _state_file(event: Event) -> Path:
    return state_dir() / f"{Path(event['session_id']).name}.json"


def _context(name: str, text: str) -> dict[str, Any] | None:
    if not text:
        return None
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": text}}


def prompt_submit(event: Event, advice: bool = True) -> dict[str, Any] | None:
    """Read path: brief the turn, and remember what it was told for the write path."""
    recent = [
        m
        for m in recent_messages(Path(event["transcript_path"]).expanduser())
        if m != event["prompt"]
    ]
    with Engine() as engine:
        briefing = engine.brief(event["prompt"], recent, advice=advice)
    _state_file(event).write_text(json.dumps({"prompt": event["prompt"], "text": briefing.text}))
    _log(
        {
            "hook": "UserPromptSubmit",
            "session": event["session_id"],
            "rules": [r.name for r in briefing.route.rules],
            "stores": briefing.stores,
            "borrowed": briefing.route.borrowed,
            "tokens": briefing.tokens,
            "ms": round(briefing.milliseconds),
        }
    )
    return _context("UserPromptSubmit", briefing.text)


def subagent_start(event: Event) -> dict[str, Any] | None:
    """Give a sub-agent the briefing of the request it was started for.

    The event does not carry the sub-agent's own prompt, so this is the parent's briefing.
    """
    saved = _state_file(event)
    text = json.loads(saved.read_text())["text"] if saved.exists() else ""
    _log(
        {
            "hook": "SubagentStart",
            "session": event["session_id"],
            "agent": event["agent_id"],
            "briefed": bool(text),
        }
    )
    return _context("SubagentStart", text)


def record_turn(event: Event) -> dict[str, Any] | None:
    """Write path: extract facts from the last message, check them, push what passes."""
    if event.get("stop_hook_active"):
        return None
    started = time.perf_counter()
    saved = _state_file(event)
    state = json.loads(saved.read_text()) if saved.exists() else {"prompt": "", "text": ""}
    reply = event.get("last_assistant_message") or ""
    record: dict[str, Any] = {"hook": event["hook_event_name"], "session": event["session_id"]}
    writer = event.get("agent_id") or event["session_id"]
    with Engine() as engine:
        named = engine.router.link(f"{state['prompt']}\n{reply}")
        subjects = [e.id for e in named if e.kind != "Field"][:MAX_SUBJECTS]
        if not subjects:
            _log({**record, "facts": 0, "reason": "the reply names no known artifact"})
            return None
        found = extract_facts(state["prompt"], reply, subjects, engine.ontology)
        kinds = {r["id"]: r["kind"] for r in engine.tables.run("lexicon")}
        checker = Checker(engine.ontology, ensure_corpus(), kinds)
        with WorkingCopy(writer, subjects) as copy:
            copy.pull(engine.graph)
            refusals = copy.propose(found.facts, state["text"], checker)
            pushed = copy.push(engine.graph)
    _log(
        {
            **record,
            "facts": len(found.facts),
            "written": pushed.written,
            "conflicts": pushed.conflicts,
            "refused": [
                {"check": r.check, "slot": r.fact.slot, "reason": r.reason} for r in refusals
            ],
            "model": found.call.model,
            "cost_usd": found.call.cost_usd,
            "input_tokens": found.call.input_tokens,
            "output_tokens": found.call.output_tokens,
            "extract_ms": found.call.milliseconds,
            "ms": round((time.perf_counter() - started) * 1000),
        }
    )
    return None


HANDLERS = {
    "UserPromptSubmit": prompt_submit,
    "SubagentStart": subagent_start,
    "Stop": record_turn,
    "SubagentStop": record_turn,
}


def main(advice: bool = True) -> None:
    """Read one hook event from stdin and answer it.

    Args:
        advice: Let a briefing say what to do with its facts. The measurement turns this off.

    An error exits with status 1, which Claude Code shows to the user without blocking the turn.
    """
    if os.environ.get(NESTED):
        return
    event = json.load(sys.stdin)
    name = event["hook_event_name"]
    answer = prompt_submit(event, advice) if name == "UserPromptSubmit" else HANDLERS[name](event)
    if answer:
        print(json.dumps(answer))
