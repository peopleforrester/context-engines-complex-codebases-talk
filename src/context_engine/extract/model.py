# ABOUTME: The shapes every extractor returns: nodes, edges and the fields of each record.
# ABOUTME: Kinds and relation types are names from ontology.yaml; loading validates them.
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, NamedTuple

from context_engine.extract.layout import Field


class Key(NamedTuple):
    """Identity of an artifact: its ontology kind and its name."""

    kind: str
    name: str


@dataclass
class Node:
    key: Key
    props: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Edge:
    src: Key
    type: str
    dst: Key
    props: dict[str, Any] = field(hash=False, compare=False, default_factory=dict)


@dataclass
class Extraction:
    """The graph of a codebase; `unresolved` lists references whose target is not known."""

    nodes: list[Node]
    edges: list[Edge]
    fields: dict[str, list[Field]]
    unresolved: list[dict[str, Any]] = field(default_factory=list)
