# ABOUTME: Calls Claude Code in print mode and returns the reply with its tokens, cost and time.
# ABOUTME: Uses the caller's own sign-in, so the demo needs no separate API key.
from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

NESTED = "CONTEXT_ENGINE_NESTED"


class ClaudeError(RuntimeError):
    """The call failed, or its output was not the expected JSON."""


@dataclass(frozen=True)
class Reply:
    text: str
    model: str
    cost_usd: float
    input_tokens: int
    output_tokens: int
    milliseconds: int
    turns: int


def ask(
    prompt: str,
    *,
    model: str,
    system: str | None = None,
    tools: str = "",
    cwd: Path | None = None,
    timeout: int = 120,
    extra: tuple[str, ...] = (),
    nested: bool = True,
) -> Reply:
    """Run one `claude -p` call with no user settings, MCP servers or saved session.

    Args:
        prompt: The user message.
        model: Model name or alias.
        system: Replaces the default system prompt when given.
        tools: Comma-separated built-in tools the call may use; none by default.
        cwd: Folder the call runs in.
        timeout: Seconds before the call is abandoned.
        extra: Further command-line arguments.
        nested: Marks the call as the engine's own, so its hooks stay silent.

    Raises:
        ClaudeError: If the process fails or reports an error.
    """
    command = [
        "claude",
        "-p",
        "--setting-sources",
        "",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--tools",
        tools,
        "--model",
        model,
        "--output-format",
        "json",
        *extra,
    ]
    if system is not None:
        command += ["--system-prompt", system]
    done = subprocess.run(
        command,
        input=prompt,
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=cwd,
        env={**os.environ, **({NESTED: "1"} if nested else {})},
        check=False,
    )
    if done.returncode != 0:
        raise ClaudeError(f"claude exited {done.returncode}: {(done.stderr or done.stdout)[-400:]}")
    data = json.loads(done.stdout)
    result = (
        data
        if isinstance(data, dict)
        else next(e for e in reversed(data) if e.get("type") == "result")
    )
    if result.get("is_error"):
        raise ClaudeError(f"claude reported an error: {result.get('result')}")
    usage = result.get("usage", {})
    read = sum(
        usage.get(k, 0)
        for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    )
    return Reply(
        result["result"],
        next(iter(result.get("modelUsage", {})), model),
        float(result["total_cost_usd"]),
        read,
        usage.get("output_tokens", 0),
        int(result["duration_ms"]),
        int(result.get("num_turns", 1)),
    )
