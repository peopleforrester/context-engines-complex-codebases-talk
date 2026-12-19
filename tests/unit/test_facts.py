# ABOUTME: The checks a fact passes before it may reach the central graph.
# ABOUTME: Includes the failure from the first live run: an agent restating its own briefing.
from pathlib import Path

import pytest

from context_engine.facts import Checker, Fact
from context_engine.ontology import load_ontology

JOB = "Step:CREASTMT.STEP010"
BRIEFING = """Dependency facts for this request:
- app/jcl/CREASTMT.JCL:53 `SORT FIELDS=(263,16,CH,A,1,16,CH,A)` uses bytes 263-278, today \
TRAN-CARD-NUM. Level 3: CVTRA05Y > CBTRN02C > TRANSACT.VSAM.KSDS > CREASTMT.STEP010
- CREASTMT.STEP010 purpose: Orders transactions by card so statements print grouped
"""


@pytest.fixture(scope="module")
def checker(carddemo: Path) -> Checker:
    return Checker(load_ontology(), carddemo, {JOB: "Step", "Copybook:COSTM01": "Copybook"})


def fact(**changes: object) -> Fact:
    base = {
        "subject": JOB,
        "attribute": "change_risk",
        "file": "app/jcl/CREASTMT.JCL",
        "line": 53,
        "value": "The SORT key at 263 must move to 268 once the merchant zip grows by five",
    }
    return Fact(**{**base, **changes})  # type: ignore[arg-type]


def refused(checker: Checker, f: Fact, briefing: str = BRIEFING) -> str:
    _, refusal = checker.check(f, briefing, {JOB}, {})
    return refusal.check if refusal else ""


def test_a_new_finding_with_evidence_passes_and_carries_the_source_line(checker: Checker) -> None:
    passed, refusal = checker.check(fact(), BRIEFING, {JOB}, {})
    assert refusal is None and passed is not None
    assert "FIELDS=(263,16" in passed.quote


@pytest.mark.parametrize(
    "value",
    [
        "SORT FIELDS uses bytes 263-278, today TRAN-CARD-NUM",
        "It orders the transactions by card so that statements print grouped",
    ],
)
def test_restating_the_briefing_is_refused(checker: Checker, value: str) -> None:
    assert refused(checker, fact(value=value, attribute="purpose")) == "echo"


def test_a_restatement_that_merges_several_lines_is_refused(checker: Checker) -> None:
    briefing = """Step CREASTMT.STEP010 (app/jcl/CREASTMT.JCL:44):
- hardcodes byte positions in: TRANSACT.VSAM.KSDS
- reads: TRANSACT.VSAM.KSDS
Recorded by earlier turns:
- CREASTMT.STEP010 change risk: SORT and OUTREC name bytes 263 and 279, so moved fields break it
"""
    merged = (
        "The step hardcodes byte positions in TRANSACT.VSAM.KSDS, so moving any fields breaks it"
    )
    assert refused(checker, fact(value=merged), briefing) == "echo"
    assert refused(checker, fact(), briefing) == ""


def test_the_same_words_pass_when_the_briefing_did_not_supply_them(checker: Checker) -> None:
    assert refused(checker, fact(value="SORT FIELDS uses bytes 263-278"), briefing="") == ""


@pytest.mark.parametrize(
    ("changes", "check"),
    [
        ({"attribute": "favorite_color"}, "ontology"),
        ({"attribute": "business_rule"}, "ontology"),
        ({"subject": "Step:NOPE.STEP01"}, "ontology"),
        ({"file": "app/jcl/NOPE.jcl"}, "evidence"),
        ({"file": "../../pyproject.toml", "line": 1}, "evidence"),
        ({"line": 9999}, "evidence"),
        ({"line": 1}, "evidence"),
        ({"subject": "Copybook:COSTM01"}, "lane"),
    ],
)
def test_each_check_refuses_what_it_should(
    checker: Checker, changes: dict[str, object], check: str
) -> None:
    assert refused(checker, fact(**changes)) == check


def test_a_value_already_recorded_is_not_written_again(checker: Checker) -> None:
    f = fact()
    _, refusal = checker.check(f, "", {JOB}, {f.slot: f.value})
    assert refusal is not None and refusal.check == "repeat"
