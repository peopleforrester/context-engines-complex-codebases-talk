# ABOUTME: What an agent learned, and the checks it passes before anyone else sees it.
# ABOUTME: Checks: ontology, lane, repeat, echo, evidence. Freshness is checked at push time.
from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path

from context_engine.ontology import Ontology

WORD = re.compile(r"[a-z0-9][a-z0-9-]*")
STOP = set(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "can",
        "for",
        "from",
        "has",
        "have",
        "in",
        "into",
        "is",
        "it",
        "its",
        "must",
        "of",
        "on",
        "or",
        "so",
        "that",
        "the",
        "their",
        "then",
        "this",
        "to",
        "was",
        "which",
        "will",
        "with",
        "would",
        "when",
        "where",
        "once",
    ]
)
ECHO_SHARE = 0.75


@dataclass(frozen=True)
class Fact:
    """One statement about one artifact, with the source line that supports it."""

    subject: str
    attribute: str
    value: str
    file: str
    line: int
    quote: str = ""

    @property
    def slot(self) -> str:
        """What the fact is about. A slot has one current value."""
        return f"{self.subject}.{self.attribute}"


@dataclass(frozen=True)
class Refusal:
    fact: Fact
    check: str
    reason: str


def content_words(text: str) -> set[str]:
    """Words that carry meaning, with a plural `s` removed so restated text still matches."""
    words = {w.strip("-") for w in WORD.findall(text.lower())} - STOP
    return {w[:-1] if len(w) > 4 and w.endswith("s") else w for w in words if len(w) > 1}


class Checker:
    """Decides whether a fact may leave an agent's working copy.

    Args:
        ontology: Defines the attributes and the kinds each may describe.
        corpus: Root of the codebase that evidence lines are read from.
        kinds: Kind of every known artifact, by id.
    """

    def __init__(self, ontology: Ontology, corpus: Path, kinds: dict[str, str]) -> None:
        self.ontology = ontology
        self.corpus = corpus.resolve()
        self.kinds = kinds

    def check(
        self, fact: Fact, briefing: str, writable: set[str], current: dict[str, str]
    ) -> tuple[Fact | None, Refusal | None]:
        """Check one fact.

        Args:
            fact: The proposed fact.
            briefing: What the agent was told this turn; restating it is not a finding.
            writable: Artifacts this agent owns.
            current: Current value of each slot the agent pulled.

        Returns:
            The fact with its source line attached, or the refusal.
        """
        if reason := self._ontology(fact):
            return None, Refusal(fact, "ontology", reason)
        if fact.subject not in writable:
            return None, Refusal(fact, "lane", f"{fact.subject} is readable here, not writable")
        if content_words(current.get(fact.slot, "")) == content_words(fact.value):
            return None, Refusal(fact, "repeat", "the slot already holds this value")
        if line := self._echo(fact, briefing):
            return None, Refusal(fact, "echo", f"restates the briefing: {line[:90]}")
        quote, reason = self._evidence(fact)
        if reason:
            return None, Refusal(fact, "evidence", reason)
        return replace(fact, quote=quote), None

    def _ontology(self, fact: Fact) -> str:
        kind = self.kinds.get(fact.subject)
        if kind is None:
            return f"{fact.subject} is not a known artifact"
        allowed = self.ontology.attributes.get(fact.attribute)
        if allowed is None:
            return f"attribute {fact.attribute} is not defined"
        return "" if kind in allowed else f"{fact.attribute} does not describe a {kind}"

    def _evidence(self, fact: Fact) -> tuple[str, str]:
        """The cited line, if it exists and shares a telling word with the claim.

        This catches invented citations. It cannot tell whether the line proves the claim.
        """
        path = (self.corpus / fact.file).resolve()
        if not path.is_relative_to(self.corpus) or not path.is_file():
            return "", f"{fact.file} is not a file in the repository"
        rows = path.read_text(encoding="utf-8", errors="replace").splitlines()
        if not 1 <= fact.line <= len(rows):
            return "", f"{fact.file} has {len(rows)} lines, not {fact.line}"
        nearby = " ".join(rows[max(0, fact.line - 3) : fact.line + 2])
        telling = {w for w in content_words(fact.value) if len(w) > 2}
        found = re.sub(r"[^a-z0-9-]+", " ", nearby.lower()).split()
        if not telling & ({w[:-1] if len(w) > 4 and w.endswith("s") else w for w in found}):
            return "", f"{fact.file}:{fact.line} shares no term with the claim"
        return rows[fact.line - 1].strip(), ""

    @staticmethod
    def _echo(fact: Fact, briefing: str) -> str:
        """What this fact restates: one briefing line, or the lines about its subject together."""
        words = content_words(fact.value)
        if not words:
            return ""
        about = _lines_about(fact.subject.split(":", 1)[-1], briefing)
        for told in [*briefing.splitlines(), " ".join(about)]:
            if len(words & content_words(told)) / len(words) >= ECHO_SHARE:
                return told
        return ""


def _lines_about(name: str, briefing: str) -> list[str]:
    """Briefing lines that name an artifact, and every line under a heading that names it."""
    out, inside = [], False
    for line in briefing.splitlines():
        if not line.startswith("- "):
            inside = name in line
        if inside or name in line:
            out.append(line)
    return out
