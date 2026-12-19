# ABOUTME: Copybook byte layouts: offsets, packed and binary sizes, OCCURS, REDEFINES.
# ABOUTME: Expected offsets for CVTRA05Y were worked out by hand from the copybook.
from pathlib import Path

from context_engine.extract.layout import parse_layout


def spans(text: str) -> dict[str, tuple[int, int]]:
    return {f.name: (f.start, f.length) for f in parse_layout(text)}


def lines(*rows: str) -> str:
    return "\n".join("       " + row for row in rows) + "\n"


def test_display_fields_follow_each_other() -> None:
    got = spans(
        lines(
            "01  REC.",
            "    05  A  PIC X(16).",
            "    05  B  PIC 9(04).",
            "    05  C  PIC S9(09)V99.",
            "    05  D  PIC XX.",
        )
    )
    assert got == {"REC": (1, 33), "A": (1, 16), "B": (17, 4), "C": (21, 11), "D": (32, 2)}


def test_packed_and_binary_sizes() -> None:
    got = spans(
        lines(
            "01  REC.",
            "    05  P  PIC S9(09)V99 COMP-3.",
            "    05  H  PIC S9(04) COMP.",
            "    05  F  PIC S9(09) BINARY.",
            "    05  Z  PIC X.",
        )
    )
    assert got == {"REC": (1, 13), "P": (1, 6), "H": (7, 2), "F": (9, 4), "Z": (13, 1)}


def test_occurs_and_redefines() -> None:
    got = spans(
        lines(
            "01  REC.",
            "    05  A  PIC X(10).",
            "    05  B REDEFINES A.",
            "        10  B1 PIC X(04).",
            "        10  B2 PIC X(06).",
            "    05  T OCCURS 3 TIMES.",
            "        10  T1 PIC X(02).",
            "    05  E PIC X.",
        )
    )
    assert got["B"] == (1, 10) and got["B2"] == (5, 6)
    assert got["T"] == (11, 6) and got["E"] == (17, 1) and got["REC"] == (1, 17)


def test_periods_inside_literals_do_not_end_a_statement() -> None:
    got = spans(
        lines("01  REC.", "    05  A  PIC X(20) VALUE 'Thank you. Bye. '.", "    05  B  PIC X.")
    )
    assert got["B"] == (21, 1)


def test_comments_and_condition_names_are_ignored() -> None:
    text = lines("01  REC.", "    05  A PIC X.", "       88  A-ON VALUE 'Y'.", "    05  B PIC X.")
    text = text.replace("       01  REC.", "      * 01 OLD.\n       01  REC.")
    assert spans(text) == {"REC": (1, 2), "A": (1, 1), "B": (2, 1)}


def test_transaction_record_matches_hand_worked_offsets(carddemo: Path) -> None:
    got = spans((carddemo / "app/cpy/CVTRA05Y.cpy").read_text())
    assert got["TRAN-RECORD"] == (1, 350)
    assert got["TRAN-MERCHANT-ZIP"] == (253, 10)
    assert got["TRAN-CARD-NUM"] == (263, 16)
    assert got["TRAN-ORIG-TS"] == (279, 26)
    assert got["TRAN-PROC-TS"] == (305, 26)
