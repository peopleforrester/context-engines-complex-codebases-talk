# ABOUTME: One agent's working copy: an in-memory graph pulled from the center for one task.
# ABOUTME: The agent reads and proposes here; only facts that pass every check are pushed back.
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from types import TracebackType
from typing import Any

import relate
from neo4j.exceptions import ConstraintError

from context_engine.config import query
from context_engine.facts import Checker, Fact, Refusal
from context_engine.stores.graph import GraphStore


@dataclass
class Push:
    """What a push did. A conflict means another writer changed the slot after the pull."""

    written: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


class WorkingCopy:
    """An in-memory Relate database holding one lane of the central graph.

    Args:
        agent: Recorded as the writer of every fact pushed from here.
        writable: Ids of the artifacts this agent owns. Their neighbors are readable only.
    """

    def __init__(self, agent: str, writable: list[str]) -> None:
        self.agent = agent
        self.writable = set(writable)
        self.local = relate.connect(":memory:")
        self.accepted: list[Fact] = []
        self.versions: dict[str, int] = {}
        self.current: dict[str, str] = {}

    def __enter__(self) -> WorkingCopy:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.local.close()

    def pull(self, graph: GraphStore) -> dict[str, int]:
        """Replace this copy with the lane as the center holds it now."""
        lane = graph.run("lane_pull", seeds=sorted(self.writable))[0]
        missing = self.writable - {a["id"] for a in lane["artifacts"]}
        if missing:
            raise ValueError(f"the central graph has no {sorted(missing)}")
        self.local.execute("MATCH (n) DETACH DELETE n")
        self.accepted = []
        by_kind: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for artifact in lane["artifacts"]:
            by_kind[artifact["kind"]].append(artifact)
        for kind, rows in by_kind.items():
            self.local.execute(
                f"UNWIND $rows AS row CREATE (n:Artifact:{kind}) SET n = row", {"rows": rows}
            )
        by_type: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for link in lane["links"]:
            by_type[link["type"]].append(link)
        for name, rows in by_type.items():
            self.local.execute(
                "UNWIND $rows AS row MATCH (a:Artifact {id: row.src}), (b:Artifact {id: row.dst}) "
                f"CREATE (a)-[r:{name}]->(b) SET r = row.props",
                {"rows": rows},
            )
        self.versions = {f["slot"]: f["version"] for f in lane["facts"]}
        self.current = {f["slot"]: f["value"] for f in lane["facts"]}
        for f in lane["facts"]:
            self._store(
                Fact(f["subject"], f["attribute"], f["value"], f["file"], f["line"], f["quote"]),
                f["version"],
            )
        return {
            "artifacts": len(lane["artifacts"]),
            "links": len(lane["links"]),
            "facts": len(lane["facts"]),
        }

    def run(self, name: str, **params: Any) -> list[dict[str, Any]]:
        """Run `queries/cypher/<name>.cypher` on this copy, the same file the center runs."""
        return list(self.local.execute(query("cypher", name), params).data())

    def _store(self, fact: Fact, version: int) -> None:
        self.local.execute(
            "MATCH (a:Artifact {id: $subject}) CREATE (f:Fact {id: $id, slot: $slot, "
            "attribute: $attribute, value: $value, file: $file, line: $line, version: $version})"
            "-[:ABOUT]->(a)",
            {
                "subject": fact.subject,
                "id": f"{fact.slot}#{version}",
                "slot": fact.slot,
                "attribute": fact.attribute,
                "value": fact.value,
                "file": fact.file,
                "line": fact.line,
                "version": version,
            },
        )

    def propose(self, facts: list[Fact], briefing: str, checker: Checker) -> list[Refusal]:
        """Check facts and keep the ones that pass; return the refusals."""
        refusals = []
        for fact in facts:
            passed, refusal = checker.check(fact, briefing, self.writable, self.current)
            if refusal:
                refusals.append(refusal)
            elif passed:
                self.accepted = [f for f in self.accepted if f.slot != passed.slot] + [passed]
                self.local.execute(
                    "MATCH (f:Fact {slot: $slot}) DETACH DELETE f", {"slot": passed.slot}
                )
                self._store(passed, self.versions.get(passed.slot, 0) + 1)
        return refusals

    def push(self, graph: GraphStore) -> Push:
        """Send accepted facts to the center, one at a time, each against the version pulled."""
        result = Push()
        for fact in self.accepted:
            base = self.versions.get(fact.slot, 0)
            try:
                rows = graph.run(
                    "push_fact",
                    subject=fact.subject,
                    slot=fact.slot,
                    base=base,
                    attribute=fact.attribute,
                    value=fact.value,
                    file=fact.file,
                    line=fact.line,
                    quote=fact.quote,
                    writer=self.agent,
                )
            except ConstraintError:
                # Two pushes passed the version test together; the unique id lets one through.
                rows = []
            if rows:
                self.versions[fact.slot] = rows[0]["version"]
                self.current[fact.slot] = fact.value
                result.written.append(fact.slot)
            else:
                result.conflicts.append(fact.slot)
        self.accepted = []
        return result
