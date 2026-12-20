# ABOUTME: Loads CardDemo into Neo4j and Postgres and runs every query file against real data.
# ABOUTME: Each path has a Cypher and a SQL version, and both must return the same rows.
from collections.abc import Iterator
from typing import Any

import pytest

from context_engine.stores.graph import GraphStore
from context_engine.stores.tables import TableStore

pytestmark = pytest.mark.integration
TRANSACT = "AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS"


@pytest.fixture(scope="module")
def stores(loaded: None) -> Iterator[tuple[GraphStore, TableStore]]:
    with GraphStore() as graph, TableStore() as tables:
        yield graph, tables


def test_layout_impact_reaches_jobs_that_never_name_the_copybook(
    stores: tuple[GraphStore, TableStore],
) -> None:
    rows = stores[0].run("layout_impact", copybook="CVTRA05Y", from_byte=253)
    found = {(r["file"].rsplit("/", 1)[-1], r["line"], r["level"]) for r in rows}
    assert {
        ("CREASTMT.JCL", 53, 3),
        ("CREASTMT.JCL", 54, 3),
        ("TRANFILE.jcl", 84, 3),
        ("TRANIDX.jcl", 27, 3),
        ("TRANREPT.jcl", 41, 4),
        ("TRANREPT.jcl", 42, 4),
        ("TRANREPT.prc", 39, 4),
        ("TRANREPT.prc", 40, 4),
        ("CORPT00C.cbl", 100, 4),
        ("SORTTEST.jcl", 23, 4),
        ("CBTRN03C.cbl", 64, 3),
    } <= found
    assert not any(r["file"].endswith("COMBTRAN.jcl") for r in rows), (
        "TRAN-ID sits before the change"
    )


def test_the_statement_layout_is_found_behind_the_sort(
    stores: tuple[GraphStore, TableStore],
) -> None:
    rows = stores[0].run("reshaped_layouts", copybook="CVTRA05Y")
    assert ("COSTM01", "CBSTM03A") in {(r["copybook"], r["program"]) for r in rows}


TWINS: list[tuple[str, dict[str, Any]]] = [
    ("layout_impact", {"copybook": "CVTRA05Y", "from_byte": 253}),
    ("layout_impact", {"copybook": "CVACT01Y", "from_byte": 1}),
    ("reshaped_layouts", {"copybook": "CVTRA05Y"}),
    ("field_moves", {"copybook": "CVTRA05Y", "field": "CVTRA05Y.TRAN-MERCHANT-ZIP"}),
    ("copybook_users", {"copybook": "CVTRA05Y"}),
    ("program_impact", {"program": "CBSTM03B"}),
    ("program_impact", {"program": "CSUTLDTC"}),
    ("program_impact", {"program": "COTRN01C"}),
    ("dataset_use", {"dataset": TRANSACT}),
    ("file_flow", {"subject": "Program:CBTRN02C"}),
    ("file_flow", {"subject": "Program:CBSTM03B"}),
    ("file_flow", {"subject": "Job:COMBTRAN"}),
    ("count_by_kind", {"kind": "Job"}),
    ("rank_by_links", {"kind": "Copybook", "relation": "COPIES", "limit": 8}),
    ("rank_by_size", {"kind": "Program", "limit": 5}),
    ("unused", {"kind": "Copybook", "relation": "COPIES"}),
    ("job_order", {"job": "TRANBKP"}),
    ("job_order", {"job": "DISCGRP"}),
    ("job_order", {"job": "CLOSEFIL"}),
]


@pytest.mark.parametrize(("name", "params"), TWINS)
def test_cypher_and_sql_agree(
    stores: tuple[GraphStore, TableStore], name: str, params: dict[str, Any]
) -> None:
    def rows(found: list[dict[str, Any]]) -> list[str]:
        return sorted(repr(sorted(r.items())) for r in found)

    cypher, sql = (rows(store.run(name, **params)) for store in stores)
    assert cypher, "the query found nothing to compare"
    assert cypher == sql


def test_shortest_path_length_agrees(stores: tuple[GraphStore, TableStore]) -> None:
    ends = {"source": "Copybook:CVTRA05Y", "target": "Job:CREASTMT"}
    cypher, sql = (store.run("path_between", **ends)[0] for store in stores)
    assert cypher["links"] == sql["links"] and cypher["chain"][0] == sql["chain"][0]


def test_search_finds_exact_strings_words_and_meaning(
    stores: tuple[GraphStore, TableStore],
) -> None:
    tables = stores[1]
    literal = tables.run("search_literal", literal="FIELDS=(263,16", limit=5)
    assert [r["file"] for r in literal] == ["app/jcl/CREASTMT.JCL"]
    assert tables.run("search_words", text="interest calculation", limit=5)
    assert tables.search_meaning("How is interest computed on an account balance?", 5)


def test_aggregates(stores: tuple[GraphStore, TableStore]) -> None:
    tables = stores[1]
    assert tables.run("count_by_kind", kind="Program")[0]["total"] == 44
    top = tables.run("rank_by_links", relation="COPIES", kind="Copybook", limit=3)
    assert top[0]["total"] >= top[1]["total"] >= top[2]["total"]
    assert tables.run("rank_by_size", kind="Program", limit=1)[0]["name"] == "COACTUPC"
    assert tables.run("unused", kind="Copybook", relation="COPIES")


def test_file_flow_names_the_jobs_on_the_other_side_of_a_file(
    stores: tuple[GraphStore, TableStore],
) -> None:
    rows = stores[0].run("file_flow", subject="Program:CBTRN02C")
    readers = {
        r["other"]
        for r in rows
        if r["use"] == "WRITES" and r["other_use"] == "READS" and r["other_kind"] == "Job"
    }
    assert {"CREASTMT", "TRANBKP", "TRANREPT", "INTCALC", "PRTCATBL"} <= readers
    assert "POSTTRAN" not in readers, "POSTTRAN is the job that runs CBTRN02C"
