# ABOUTME: Decides what a request is about and which store answers it, from config/routing.yaml.
# ABOUTME: Deterministic: no model call, so the same words always take the same route.
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from context_engine.corpus import ROOT
from context_engine.ontology import Ontology

RULES = ROOT / "config" / "routing.yaml"
TOKEN = re.compile(r"[A-Za-z0-9_$#@][A-Za-z0-9_.$#@-]*")
EXTENSION = re.compile(r"\.(cbl|cpy|jcl|prc|bms|csd|ddl)$", re.I)
QUOTED = re.compile(r"'([^']{3,})'|\"([^\"]{3,})\"|`([^`]{3,})`")
CODE_LIKE = re.compile(r"^(?=.*[-_\d])[A-Z][A-Z0-9_-]{4,}$")
DATASET_PREFIX = "AWS.M2.CARDDEMO."


@dataclass(frozen=True)
class Entity:
    """An artifact the request names, and the words that named it."""

    id: str
    kind: str
    name: str
    words: str


@dataclass(frozen=True)
class Rule:
    name: str
    store: str
    queries: tuple[str, ...]
    why: str
    entities: Any
    words: tuple[str, ...]
    unless: tuple[str, ...]
    at_least: int
    minimum_score: float
    advice: str = ""
    named_only: bool = False


@dataclass
class Route:
    """What a request resolved to: its subject, the rules that fired, and the text used."""

    text: str
    entities: list[Entity]
    rules: list[Rule]
    literals: list[str] = field(default_factory=list)
    kinds: list[str] = field(default_factory=list)
    borrowed: bool = False
    resolved: bool = False


class Router:
    """Links a request to known artifacts, then applies the rules in order."""

    def __init__(
        self, names: Iterable[tuple[str, str, str]], ontology: Ontology, path: Path = RULES
    ) -> None:
        raw = yaml.safe_load(path.read_text())
        self.budget_tokens = int(raw["budget_tokens"])
        self.budget_tokens_per_extra_change = int(raw["budget_tokens_per_extra_change"])
        self.budget_characters = int(raw["budget_characters"])
        self.follow_up = raw["follow_up"]
        self.describe = raw["describe"]
        self.rules = [
            Rule(
                r["name"],
                r["store"],
                tuple(r["queries"]),
                r["why"],
                r.get("entities"),
                tuple(r.get("words", ())),
                tuple(r.get("unless", ())),
                r.get("at_least", 1),
                float(r.get("minimum_score", 0)),
                r.get("advice", ""),
                bool(r.get("named_only", False)),
            )
            for r in raw["rules"]
        ]
        self.phrases = {
            kind: [p.lower() for p in spec.get("phrases", [])]
            for kind, spec in ontology.kinds.items()
        }
        self.by_name: dict[str, list[Entity]] = {}
        self.by_phrase: dict[str, list[Entity]] = {}
        for identity, kind, name in names:
            for alias in self._aliases(kind, name):
                self.by_name.setdefault(alias, []).append(Entity(identity, kind, name, alias))
            if kind == "Field":
                words = name.split(".")[-1].split("-")[1:]
                if len(words) > 1:
                    phrase = " ".join(words).lower()
                    self.by_phrase.setdefault(phrase, []).append(
                        Entity(identity, kind, name, phrase)
                    )

    @staticmethod
    def _aliases(kind: str, name: str) -> set[str]:
        if kind == "Field":
            return {name, name.split(".")[-1]}
        if kind == "Dataset":
            short = name.removeprefix(DATASET_PREFIX)
            aliases = {name, short}
            if short.endswith(".VSAM.KSDS"):
                aliases.add(short.split(".")[0])
            return aliases
        return {name}

    def link(self, text: str) -> list[Entity]:
        """Artifacts the text names, in the order it names them."""
        found: dict[str, Entity] = {}
        for match in TOKEN.finditer(text):
            token = match.group().rstrip(".-").upper()
            token = EXTENSION.sub("", token)
            if len(token) < 4:
                continue
            candidates = self.by_name.get(token, [])
            for entity in self._prefer_stated_kind(candidates, text, match):
                found.setdefault(entity.id, entity)
        if not any(e.kind == "Field" for e in found.values()):
            spoken = " ".join(re.findall(r"[a-z0-9]+", text.lower()))
            for phrase, entities in self.by_phrase.items():
                if re.search(rf"\b{re.escape(phrase)}\b", spoken):
                    for entity in entities:
                        found.setdefault(entity.id, entity)
        return self._narrow_fields(list(found.values()))

    def _prefer_stated_kind(
        self, candidates: list[Entity], text: str, match: re.Match[str]
    ) -> list[Entity]:
        """When a name belongs to several kinds, keep the kind written beside it."""
        if len({e.kind for e in candidates}) < 2:
            return candidates
        around = (
            text[max(0, match.start() - 22) : match.start()]
            + " "
            + text[match.end() : match.end() + 12]
        ).lower()
        stated = [
            e
            for e in candidates
            if any(re.search(rf"\b{p}\b", around) for p in self.phrases.get(e.kind, []))
        ]
        return stated or candidates

    @staticmethod
    def _narrow_fields(entities: list[Entity]) -> list[Entity]:
        """A field named together with its copybook means that copybook's field.

        Fields come first: a field is the more exact subject than the copybook holding it.
        """
        books = {e.name for e in entities if e.kind == "Copybook"}
        fields = [e for e in entities if e.kind == "Field"]
        inside = [e for e in fields if e.name.split(".")[0] in books]
        return (inside or fields) + [e for e in entities if e.kind != "Field"]

    def kinds_in(self, text: str) -> list[str]:
        """Kinds of artifact the text mentions by an everyday word, singular or plural."""
        lowered = text.lower()
        hits = [
            (m.start(), -len(phrase), kind)
            for kind, phrases in self.phrases.items()
            for phrase in phrases
            if (m := re.search(rf"\b{phrase}s?\b", lowered))
        ]
        return [kind for _, _, kind in sorted(hits)]

    def route(self, prompt: str, recent: Iterable[str] = ()) -> Route:
        """Resolve a prompt.

        Args:
            prompt: The message the user just sent.
            recent: Earlier messages, oldest first, used when the prompt is a follow-up.
        """
        text, borrowed = prompt, False
        entities = self.link(prompt)
        if not entities and self._is_follow_up(prompt):
            for message in reversed(list(recent)):
                if entities := self.link(message):
                    text, borrowed = f"{message}\n{prompt}", True
                    break
        literals = self._literals(text, entities)
        fired: list[Rule] = []
        for rule in self.rules:
            if self._holds(rule, text, entities, literals, [r.name for r in fired]):
                fired.append(rule)
        return Route(text, entities, fired, literals, self.kinds_in(text), borrowed)

    def route_resolved(self, route: Route, entities: list[Entity]) -> Route:
        """Apply the rules again with artifacts found by description instead of by name.

        Rules marked `named_only` stay out: a guess is good enough to look something up, and not
        to declare what a change breaks.
        """
        fired: list[Rule] = []
        for rule in self.rules:
            if rule.named_only or rule.entities in ("none", "literal"):
                continue
            if self._holds(rule, route.text, entities, [], [r.name for r in fired]):
                fired.append(rule)
        return Route(route.text, entities, fired, [], route.kinds, route.borrowed, True)

    def _is_follow_up(self, prompt: str) -> bool:
        words = prompt.lower().split()
        return len(words) <= self.follow_up["max_words"] and any(
            w.strip(".!?") in self.follow_up["words"] for w in words
        )

    def _literals(self, text: str, entities: list[Entity]) -> list[str]:
        """Quoted strings, and code-like names no store knows as an artifact."""
        quoted = [next(g for g in m.groups() if g) for m in QUOTED.finditer(text)]
        known = {e.words for e in entities}
        names = [t.rstrip(".") for t in TOKEN.findall(QUOTED.sub(" ", text))]
        return quoted + [
            n for n in names if CODE_LIKE.match(n) and n not in known and n not in self.by_name
        ]

    @staticmethod
    def _holds(
        rule: Rule, text: str, entities: list[Entity], literals: list[str], fired: list[str]
    ) -> bool:
        if set(rule.unless) & set(fired):
            return False
        if rule.entities == "none" and entities:
            return False
        if rule.entities == "literal" and not literals:
            return False
        wanted = rule.entities if isinstance(rule.entities, list) else None
        if wanted and len([e for e in entities if e.kind in wanted]) < rule.at_least:
            return False
        lowered = text.lower()
        return not rule.words or any(
            re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", lowered) for w in rule.words
        )
