# ABOUTME: The measurement's scoring, and that its question set is complete and grounded.
# ABOUTME: Every needed item must occur somewhere in CardDemo, so no truth is a typo.
from collections import Counter
from pathlib import Path

from context_engine.measure import Question, fill, holds, load_questions, score


def test_needs_match_whole_words_and_alternatives() -> None:
    assert holds("CREASTMT", "app/jcl/CREASTMT.JCL:53")
    assert not holds("44", "bytes 1440")
    assert holds("COPAUS1C|COPAUS2C", "see COPAUS2C")


def test_share_counts_what_is_present() -> None:
    result = score(Question("q", "chain", "?", ("A1", "B2")), "only A1 here", 1.0)
    assert result.share == 0.5 and result.missing == ("B2",)


def test_an_unanswerable_question_needs_silence() -> None:
    question = Question("q", "unanswerable", "?", ())
    assert score(question, "", 1.0).share == 1 and score(question, "anything", 1.0).share == 0


def test_fill_stops_at_the_budget() -> None:
    assert fill(["x" * 100, "y" * 100, "z" * 100], 140).count("\n") == 1


def test_the_question_set_is_balanced_and_its_names_exist(carddemo: Path) -> None:
    questions = load_questions()
    assert set(Counter(q.type for q in questions).values()) == {8}
    names = " ".join(str(p.relative_to(carddemo)) for p in carddemo.rglob("*"))
    code = " ".join(
        p.read_text(errors="replace")
        for p in (carddemo / "app").rglob("*")
        if p.is_file() and "data" not in p.parts[-3:]
    )
    for question in questions:
        for need in question.needs:
            if not need.isdigit():
                assert holds(need, names) or holds(need, code), (question.id, need)
