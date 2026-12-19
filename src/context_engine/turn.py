# ABOUTME: Turns one agent reply into candidate facts with a single call to a small model.
# ABOUTME: The model only proposes; facts.py decides what is kept.
from __future__ import annotations

import json
from dataclasses import dataclass

from context_engine.claude import ClaudeError, Reply, ask
from context_engine.facts import Fact
from context_engine.ontology import Ontology

MODEL = "haiku"
SYSTEM = """You extract durable facts about a codebase from one turn of a coding session.
Reply with one JSON object and nothing else:
{{"facts": [{{"subject": "<id>", "attribute": "<attribute>", "value": "<one plain sentence>",
"file": "<path>", "line": <number>}}]}}
Rules:
- subject is one of the SUBJECTS ids, copied exactly.
- attribute is one of: {attributes}.
- file and line come from a citation in the reply that supports the fact. No citation, no fact.
- Record what the reply states as true. Skip plans, questions, guesses and talk about the session.
- One fact per subject and attribute, {limit} at most. With none, reply {{"facts": []}}."""


@dataclass(frozen=True)
class Candidates:
    facts: list[Fact]
    call: Reply


def extract_facts(
    prompt: str, reply: str, subjects: list[str], ontology: Ontology, limit: int = 6
) -> Candidates:
    """Ask the small model for the facts a reply states.

    Args:
        prompt: What the user asked.
        reply: The agent's last message.
        subjects: Ids the facts may be about.
        ontology: Supplies the attributes.
        limit: Most facts to return.
    """
    kinds = {s.split(":", 1)[0] for s in subjects}
    attributes = ", ".join(
        f"{name} ({'/'.join(sorted(on & kinds))})"
        for name, on in ontology.attributes.items()
        if on & kinds
    )
    body = f"SUBJECTS:\n{chr(10).join(subjects)}\n\nUSER:\n{prompt}\n\nREPLY:\n{reply}"
    call = ask(body, model=MODEL, system=SYSTEM.format(attributes=attributes, limit=limit))
    return Candidates(parse(call.text), call)


def parse(text: str) -> list[Fact]:
    """Read the model's JSON. A malformed reply is an error, never an empty result."""
    body = text.strip()
    if body.startswith("```"):
        body = body.split("\n", 1)[1].rsplit("```", 1)[0]
    try:
        rows = json.loads(body)["facts"]
        return [
            Fact(
                str(r["subject"]),
                str(r["attribute"]),
                str(r["value"]),
                str(r["file"]),
                int(r["line"]),
            )
            for r in rows
        ]
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise ClaudeError(f"extraction reply is not the expected JSON: {text[:200]!r}") from exc
