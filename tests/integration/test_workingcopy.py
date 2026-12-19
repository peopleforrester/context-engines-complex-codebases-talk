# ABOUTME: Working copies against the live graph: pull a lane, query it offline, push what passes.
# ABOUTME: Two agents writing the same slot must not overwrite each other silently.
from collections.abc import Iterator
from pathlib import Path

import pytest

from context_engine.facts import Checker, Fact
from context_engine.ontology import load_ontology
from context_engine.stores.graph import GraphStore
from context_engine.workingcopy import WorkingCopy

pytestmark = pytest.mark.integration
STEP, BOOK = "Step:CREASTMT.STEP010", "Copybook:CVTRA05Y"


@pytest.fixture
def graph(loaded: None) -> Iterator[GraphStore]:
    with GraphStore() as g:
        g.cypher("MATCH (f:Fact) WHERE f.writer STARTS WITH 'test-' DETACH DELETE f")
        yield g
        g.cypher("MATCH (f:Fact) WHERE f.writer STARTS WITH 'test-' DETACH DELETE f")


@pytest.fixture
def checker(carddemo: Path, graph: GraphStore) -> Checker:
    rows = graph.cypher("MATCH (a:Artifact) RETURN a.id AS id, a.kind AS kind")
    return Checker(load_ontology(), carddemo, {r["id"]: r["kind"] for r in rows})


def finding(value: str) -> Fact:
    return Fact(STEP, "change_risk", value, "app/jcl/CREASTMT.JCL", 53)


def test_a_lane_is_small_and_answers_the_same_query(graph: GraphStore) -> None:
    with WorkingCopy("test-a", [STEP, BOOK]) as copy:
        size = copy.pull(graph)
        total = graph.cypher("MATCH (a:Artifact) RETURN count(a) AS n")[0]["n"]
        assert 5 < size["artifacts"] < total / 4
        rows = copy.run("layout_impact", copybook="CVTRA05Y", from_byte=253)
        assert ("CREASTMT.STEP010", 53) in {(r["holder"], r["line"]) for r in rows}


def test_checked_facts_reach_the_center_and_refused_ones_do_not(
    graph: GraphStore, checker: Checker
) -> None:
    with WorkingCopy("test-a", [STEP]) as copy:
        copy.pull(graph)
        good = finding("SORT key 263 has to become 268")
        bad = Fact(BOOK, "change_status", "FILLER shrinks", "app/cpy/CVTRA05Y.cpy", 18)
        refusals = copy.propose([good, bad], "", checker)
        assert [r.check for r in refusals] == ["lane"]
        assert graph.run("facts_about", ids=[STEP]) == []
        assert copy.push(graph).written == [good.slot]
    assert [r["value"] for r in graph.run("facts_about", ids=[STEP])] == [good.value]


def test_the_second_writer_of_a_slot_gets_a_conflict(graph: GraphStore, checker: Checker) -> None:
    with WorkingCopy("test-a", [STEP]) as a, WorkingCopy("test-b", [STEP]) as b:
        a.pull(graph)
        b.pull(graph)
        a.propose([finding("SORT key 263 has to become 268")], "", checker)
        b.propose([finding("SORT key 263 can stay")], "", checker)
        assert a.push(graph).conflicts == []
        assert b.push(graph).conflicts == [f"{STEP}.change_risk"]
        b.pull(graph)
        b.propose([finding("SORT key 263 becomes 268 and OUTREC changes too")], "", checker)
        assert b.push(graph).written == [f"{STEP}.change_risk"]
    history = graph.run("fact_history", slot=f"{STEP}.change_risk")
    assert [(h["version"], h["writer"]) for h in history] == [(2, "test-b"), (1, "test-a")]
