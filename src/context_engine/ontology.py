# ABOUTME: Loads an ontology file and holds everything extracted or recorded to it.
# ABOUTME: A kind, relation or attribute it does not define is refused, or filtered on request.
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from context_engine.corpus import ROOT
from context_engine.extract.model import Edge, Extraction, Key, Node

FULL = ROOT / "config" / "ontology.yaml"
NARROW = ROOT / "config" / "ontology-narrow.yaml"


class OntologyError(ValueError):
    """Something does not fit the ontology."""


@dataclass(frozen=True)
class Relation:
    name: str
    sources: frozenset[str]
    targets: frozenset[str]
    meaning: str


@dataclass(frozen=True)
class Ontology:
    kinds: dict[str, dict[str, Any]]
    relations: dict[str, Relation]
    attributes: dict[str, frozenset[str]]

    def problem(self, edge: Edge) -> str:
        """Why an edge does not conform, or an empty string."""
        relation = self.relations.get(edge.type)
        if relation is None:
            return f"relation {edge.type} is not defined"
        if edge.src.kind not in relation.sources:
            return f"{edge.type} cannot start at a {edge.src.kind}"
        if edge.dst.kind not in relation.targets:
            return f"{edge.type} cannot end at a {edge.dst.kind}"
        return ""

    def validate(self, extraction: Extraction) -> None:
        """Raise on the first node or edge the ontology does not define.

        Raises:
            OntologyError: Naming the offending node or edge.
        """
        for node in extraction.nodes:
            if node.key.kind not in self.kinds:
                raise OntologyError(f"kind {node.key.kind} is not defined ({node.key.name})")
        for edge in extraction.edges:
            if problem := self.problem(edge):
                raise OntologyError(f"{edge.src.name} -> {edge.dst.name}: {problem}")

    def restrict(self, extraction: Extraction) -> Extraction:
        """The part of an extraction this ontology can express."""
        return Extraction(
            [n for n in extraction.nodes if n.key.kind in self.kinds],
            [e for e in extraction.edges if not self.problem(e)],
            extraction.fields if "Field" in self.kinds else {},
            extraction.unresolved,
        )


def load_ontology(path: Path = FULL) -> Ontology:
    """Read an ontology file and check that its relations and attributes use defined kinds."""
    raw = yaml.safe_load(path.read_text())
    kinds = raw["kinds"]
    relations = {
        name: Relation(name, frozenset(r["from"]), frozenset(r["to"]), r["meaning"])
        for name, r in raw["relations"].items()
    }
    attributes = {name: frozenset(a["about"]) for name, a in raw["attributes"].items()}
    used = [(r.name, r.sources | r.targets) for r in relations.values()] + list(attributes.items())
    for name, named in used:
        if unknown := named - set(kinds):
            raise OntologyError(f"{path.name}: {name} uses undefined kinds {sorted(unknown)}")
    return Ontology(kinds, relations, attributes)


def with_fields(extraction: Extraction) -> Extraction:
    """Add a Field node and a HAS_FIELD edge for every named item in a copybook record."""
    nodes, edges = list(extraction.nodes), list(extraction.edges)
    paths = {n.key.name: n.props.get("path", "") for n in nodes if n.key.kind == "Copybook"}
    seen: set[Key] = set()
    for book, fields in extraction.fields.items():
        for f in fields:
            key = Key("Field", f"{book}.{f.name}")
            if f.name == "FILLER" or key in seen:
                continue
            seen.add(key)
            props = {
                "start": f.start,
                "length": f.length,
                "line": f.line,
                "record": f.record,
                "picture": f.picture,
                "path": paths[book],
                "field": f.name,
            }
            nodes.append(Node(key, props))
            edges.append(
                Edge(Key("Copybook", book), "HAS_FIELD", key, {"file": paths[book], "line": f.line})
            )
    return Extraction(nodes, edges, extraction.fields, extraction.unresolved)
