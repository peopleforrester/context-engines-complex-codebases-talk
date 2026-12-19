# ABOUTME: The installed command end to end: check, brief, and the hooks fed real event JSON.
# ABOUTME: Tests marked `live` also call Claude Code and cost a fraction of a cent.
import json
import os
import subprocess
from pathlib import Path

import pytest

from context_engine.stores.graph import GraphStore

pytestmark = pytest.mark.e2e
CHANGE = "Widen TRAN-MERCHANT-ZIP in app/cpy/CVTRA05Y.cpy from 10 to 15 characters."


def run(*args: str, stdin: str = "", state: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, **({"CONTEXT_ENGINE_STATE": str(state)} if state else {})}
    env.pop("CONTEXT_ENGINE_NESTED", None)
    return subprocess.run(
        ["context-engine", *args], input=stdin, env=env, capture_output=True, text=True, check=False
    )


def transcript(path: Path, *messages: tuple[str, str]) -> Path:
    rows = [
        {"type": role, "message": {"role": role, "content": [{"type": "text", "text": text}]}}
        for role, text in messages
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return path


def test_check_passes_every_part(loaded: None) -> None:
    done = run("check")
    # onnxruntime logs a warning about graphics cards on some virtual machines.
    errors = [row for row in done.stderr.splitlines() if "onnxruntime:Default" not in row]
    assert done.returncode == 0 and "FAIL" not in done.stdout and not errors


def test_brief_prints_the_chain_and_its_route(loaded: None) -> None:
    done = run("brief", CHANGE)
    assert "CREASTMT.JCL:53" in done.stdout and "layout_change -> graph" in done.stderr


def test_the_prompt_hook_briefs_a_follow_up_from_the_transcript(
    loaded: None, tmp_path: Path
) -> None:
    history = transcript(
        tmp_path / "t.jsonl", ("assistant", CHANGE + " Shall I?"), ("user", "yes, do that")
    )
    event = {
        "hook_event_name": "UserPromptSubmit",
        "session_id": "test-session",
        "transcript_path": str(history),
        "prompt": "yes, do that",
    }
    done = run("hook", stdin=json.dumps(event), state=tmp_path)
    answer = json.loads(done.stdout)["hookSpecificOutput"]
    assert answer["hookEventName"] == "UserPromptSubmit"
    assert "CREASTMT.JCL:53" in answer["additionalContext"]
    started = run(
        "hook",
        state=tmp_path,
        stdin=json.dumps(
            {"hook_event_name": "SubagentStart", "session_id": "test-session", "agent_id": "a1"}
        ),
    )
    assert "CREASTMT.JCL:53" in started.stdout


def test_the_prompt_hook_stays_silent_for_small_talk(loaded: None, tmp_path: Path) -> None:
    event = {
        "hook_event_name": "UserPromptSubmit",
        "session_id": "quiet",
        "transcript_path": str(tmp_path / "none.jsonl"),
        "prompt": "Thanks, looks good",
    }
    done = run("hook", stdin=json.dumps(event), state=tmp_path)
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


@pytest.mark.live
def test_the_stop_hook_saves_a_finding_and_refuses_the_restated_briefing(
    loaded: None, tmp_path: Path
) -> None:
    slot = "Step:TRANIDX.STEP20.change_risk"
    with GraphStore() as graph:
        graph.cypher("MATCH (f:Fact {writer: 'test-live'}) DETACH DELETE f")
        state = {"prompt": CHANGE, "text": run("brief", CHANGE).stdout}
        (tmp_path / "test-live.json").write_text(json.dumps(state))
        reply = (
            "TRANIDX.STEP20 is risky: KEYS(26 304) is zero-based, so the offset must become "
            "309 or the index silently holds timestamps shifted by five characters "
            "(app/jcl/TRANIDX.jcl:27)."
        )
        event = {
            "hook_event_name": "Stop",
            "session_id": "test-live",
            "stop_hook_active": False,
            "last_assistant_message": reply,
            "transcript_path": "",
        }
        done = run("hook", stdin=json.dumps(event), state=tmp_path)
        assert done.returncode == 0, done.stderr
        record = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[-1])
        history = graph.run("fact_history", slot=slot)
        graph.cypher("MATCH (f:Fact {writer: 'test-live'}) DETACH DELETE f")
    assert slot in record["written"], record
    assert history[0]["writer"] == "test-live"
    assert record["cost_usd"] < 0.001
