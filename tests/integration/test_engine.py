# ABOUTME: Briefings built from the live stores: the far dependents, the budget, and silence.
# ABOUTME: The headline case is a job three links from the copybook it depends on.
from collections.abc import Iterator

import pytest

from context_engine.demo import TASKS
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
    briefing = engine.brief(CHANGE, budget_tokens=520)
    assert briefing.tokens <= 520
    assert "more not shown" in briefing.text and "CREASTMT.JCL:53" in briefing.text


def test_small_talk_gets_nothing(engine: Engine) -> None:
    assert engine.brief("Thanks, that looks good").text == ""


def test_counts_come_from_tables(engine: Engine) -> None:
    briefing = engine.brief("How many programs are there?")
    assert "44" in briefing.text and briefing.stores == ["sql"]


def test_chain_queries_run_on_sql_too(loaded: None) -> None:
    with Engine(chains="sql") as sql, Engine() as graph:
        assert sql.brief(CHANGE).text == graph.brief(CHANGE).text


def test_a_file_question_lists_who_is_on_the_other_side(engine: Engine) -> None:
    text = engine.brief("Which jobs read the files that CBTRN02C writes?").text
    first = next(row for row in text.splitlines() if row.startswith("- "))
    assert first.startswith("- writes ")
    written = [row for row in text.splitlines() if "TCATBALF.VSAM.KSDS" in row and "writes" in row]
    assert "INTCALC" in written[0] and "PRTCATBL" in written[0]


def test_a_layout_briefing_asks_for_the_fixes_unless_told_not_to(engine: Engine) -> None:
    advised, plain = engine.brief(CHANGE), engine.brief(CHANGE, advice=False)
    assert advised.route.rules[0].advice
    assert advised.route.rules[0].advice in advised.text
    assert advised.route.rules[0].advice not in plain.text
    assert "advice" not in engine.brief("Tell me about CBSTM03A").text


def test_four_changes_in_one_request_keep_the_short_facts_too(engine: Engine) -> None:
    briefing = engine.brief(TASKS["release"])
    assert "COSTM01" in briefing.text and "EXP-TRAN-MERCHANT-ZIP" in briefing.text
    for place in ("CARDFILE.jcl:85", "XREFFILE.jcl:74", "TCATBALF.jcl:40", "PRTCATBL.jcl:49"):
        assert place in briefing.text, place
    assert len(briefing.text) <= engine.router.budget_characters


def test_a_description_stands_in_for_a_missing_name(engine: Engine) -> None:
    briefing = engine.brief("Which jobs load the disclosure group file?")
    assert briefing.route.resolved
    assert "DISCGRP" in briefing.text
    assert "The request names no artifact" in briefing.text


def test_a_description_never_declares_what_a_change_breaks(engine: Engine) -> None:
    briefing = engine.brief("Change the record that holds sign-on credentials.")
    assert briefing.route.resolved
    assert "layout_change" not in [rule.name for rule in briefing.route.rules]


def test_a_product_the_code_never_mentions_gets_nothing(engine: Engine) -> None:
    assert engine.brief("Which Kafka topic does the billing service publish to?").text == ""
    assert engine.brief("How does the Db2 extract unload transaction types?").text != ""


def test_a_question_about_a_named_file_gets_passages_from_that_file(engine: Engine) -> None:
    text = engine.brief("What does COSGN00C do when the password is wrong?").text
    assert "Passages of COSGN00C closest to the request:" in text
