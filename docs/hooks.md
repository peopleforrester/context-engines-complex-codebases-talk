<!-- ABOUTME: Installing the Claude Code hooks, what each one does and where to see its work. -->
<!-- ABOUTME: Behavior checked against the Claude Code hooks reference on 2026-12-19. -->

# Hooks

```bash
uv run context-engine settings > tmp/hooks.json
cd data/carddemo && claude --settings ../../tmp/hooks.json
```

`settings --read-only` leaves the write path out.

| Event | Does | Time limit |
|---|---|---|
| `UserPromptSubmit` | Adds the briefing to the prompt | 30 s |
| `SubagentStart` | Gives a sub-agent the briefing written for the parent's request | 30 s |
| `Stop` | Extracts facts from the last message, checks them, pushes what passes | 180 s |
| `SubagentStop` | The same for a sub-agent's last message | 180 s |

Each event appends one line to `data/sessions/log.jsonl`: the rules that fired, tokens,
milliseconds, facts written, facts refused with the reason, and the cost of extraction.

Limits set by Claude Code:

- A hook may add at most 10,000 characters to a prompt. The briefing stops at 9,500.
- `SubagentStart` does not include the sub-agent's own prompt.
- An error in a hook is shown to the user and does not block the turn. If a database is down, the
  turn continues without a briefing and the message says so.

The write path waits for extraction before the next prompt. To run it in the background instead, set
`"async": true` on the `Stop` and `SubagentStop` entries; a prompt sent in the first seconds after a
turn may then miss that turn's facts.
