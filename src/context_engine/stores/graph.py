# ABOUTME: The dependency graph in Neo4j: loads an extraction and runs named Cypher files.
# ABOUTME: Reloading replaces the artifacts and keeps recorded facts on the artifacts that remain.
from __future__ import annotations

from types import TracebackType
from typing import Any

from neo4j import GraphDatabase

from context_engine.config import query, settings
from context_engine.extract.model import Extraction, Key


def node_id(key: Key) -> str:
    return f"{key.kind}:{key.name}"


class GraphStore:
    """One connection to the central graph."""

    def __init__(self) -> None:
        s = settings()
        # Before the first fact is written, Neo4j warns that the fact types do not exist yet.
        self.driver = GraphDatabase.driver(
            s.neo4j_uri,
            auth=(s.neo4j_user, s.neo4j_password),
            notifications_disabled_classifications=["UNRECOGNIZED"],
        )

    def __enter__(self) -> GraphStore:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.driver.close()

    def cypher(self, text: str, **params: Any) -> list[dict[str, Any]]:
        """Run Cypher text and return its rows."""
        records, _, _ = self.driver.execute_query(text, params)
        return [r.data() for r in records]

    def run(self, name: str, **params: Any) -> list[dict[str, Any]]:
        """Run `queries/cypher/<name>.cypher`."""
        return self.cypher(query("cypher", name), **params)

    def load(self, extraction: Extraction) -> dict[str, int]:
        """Replace the dependency graph with this extraction, in one transaction per batch."""
        lines = [row for row in query("cypher", "schema").splitlines() if not row.startswith("//")]
        for statement in filter(str.strip, "\n".join(lines).split(";")):
            self.cypher(statement)
        wanted = [node_id(n.key) for n in extraction.nodes]
        self.cypher("MATCH (:Artifact)-[r]->(:Artifact) DELETE r")
        self.cypher("MATCH (n:Artifact) WHERE NOT n.id IN $wanted DETACH DELETE n", wanted=wanted)
        by_kind: dict[str, list[dict[str, Any]]] = {}
        for node in extraction.nodes:
            props = {
                **node.props,
                "id": node_id(node.key),
                "kind": node.key.kind,
                "name": node.key.name,
            }
            by_kind.setdefault(node.key.kind, []).append(props)
        for kind, rows in by_kind.items():
            self.cypher(
                f"UNWIND $rows AS row MERGE (n:Artifact {{id: row.id}}) SET n = row SET n:{kind}",
                rows=rows,
            )
        by_type: dict[str, list[dict[str, Any]]] = {}
        for edge in extraction.edges:
            by_type.setdefault(edge.type, []).append(
                {"src": node_id(edge.src), "dst": node_id(edge.dst), "props": edge.props}
            )
        for name, rows in by_type.items():
            self.cypher(
                f"UNWIND $rows AS row MATCH (a:Artifact {{id: row.src}}), "
                f"(b:Artifact {{id: row.dst}}) CREATE (a)-[r:{name}]->(b) "
                "SET r = row.props",
                rows=rows,
            )
        return {"nodes": len(extraction.nodes), "edges": len(extraction.edges)}
