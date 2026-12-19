# ABOUTME: Briefings built from the live stores: the far dependents, the budget, and silence.
# ABOUTME: The headline case is a job three links from the copybook it depends on.
from collections.abc import Iterator

import pytest

from context_engine.engine import Engine

pytestmark = pytest.mark.integration
CHANGE = "Widen TRAN-MERCHANT-ZIP in CVTRA05Y from 10 to 15 characters. What breaks?"


@pytest.fixture(scope="module")
def engine(loaded: None) -> Iterator[Engine]:
    with Engine() as e:
        yield e


def test_the_third_level_dependent_comes_first(engine: Engine) -> None:
    text = engine.brief(CHANGE).text
    first = next(row for row in text.splitlines() if row.startswith("- "))
    assert "app/jcl/CREASTMT.JCL:53" in first and "TRAN-CARD-NUM" in first
    for place in (
        "CREASTMT.JCL:54",
        "TRANFILE.jcl:84",
        "TRANIDX.jcl:27",
        "TRANREPT.jcl:41",
        "TRANREPT.prc:40",
        "COSTM01",
        "CBTRN02C",
    ):
        assert place in text, place


def test_a_follow_up_gets_the_same_briefing(engine: Engine) -> None:
    follow = engine.brief("yes, do that", ["Earlier talk.", CHANGE])
    assert "CREASTMT.JCL:53" in follow.text


def test_every_briefing_fits_its_budget(engine: Engine) -> None:
    for text in (
        CHANGE,
        "Tell me about COACTUPC",
        "Where are credit card numbers validated?",
        "Who uses the TRANSACT file?",
    ):
        briefing = engine.brief(text)
        assert 0 < briefing.tokens <= engine.router.budget_tokens
        assert len(briefing.text) <= engine.router.budget_characters


def test_a_tight_budget_drops_whole_lines_and_says_so(engine: Engine) -> None:
    briefing = engine.brief(CHANGE, budget_tokens=250)
    assert briefing.tokens <= 250
    assert "more not shown" in briefing.text and "CREASTMT.JCL:53" in briefing.text


def test_small_talk_gets_nothing(engine: Engine) -> None:
    assert engine.brief("Thanks, that looks good").text == ""


def test_counts_come_from_tables(engine: Engine) -> None:
    briefing = engine.brief("How many programs are there?")
    assert "44" in briefing.text and briefing.stores == ["sql"]


def test_chain_queries_run_on_sql_too(loaded: None) -> None:
    with Engine(chains="sql") as sql, Engine() as graph:
        assert sql.brief(CHANGE).text == graph.brief(CHANGE).text
