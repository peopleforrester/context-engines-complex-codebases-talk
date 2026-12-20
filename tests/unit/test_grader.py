# ABOUTME: The grader reads only files: it fails the half-done change and passes the full one.
# ABOUTME: The full change is written out here, so a reader can see what "done" means.
import shutil
from pathlib import Path

import pytest

from context_engine.grader import grade, grade_release

ZIP = (
    "app/cpy/CVTRA05Y.cpy",
    [
        (
            "TRAN-MERCHANT-ZIP                       PIC X(10)",
            "TRAN-MERCHANT-ZIP                       PIC X(15)",
        ),
        (
            "FILLER                                  PIC X(20)",
            "FILLER                                  PIC X(15)",
        ),
    ],
)
SYMNAMES = [
    ("TRAN-CARD-NUM,263,16,ZD", "TRAN-CARD-NUM,268,16,ZD"),
    ("TRAN-PROC-DT,305,10,CH", "TRAN-PROC-DT,310,10,CH"),
]
FULL = [
    ZIP,
    (
        "app/jcl/CREASTMT.JCL",
        [
            ("SORT FIELDS=(263,16,", "SORT FIELDS=(268,16,"),
            (
                "OUTREC FIELDS=(1:263,16,17:1,262,279:279,50)",
                "OUTREC FIELDS=(1:268,16,17:1,267,284:284,50)",
            ),
        ],
    ),
    (
        "app/cpy/COSTM01.CPY",
        [
            (
                "TRNX-MERCHANT-ZIP                   PIC X(10)",
                "TRNX-MERCHANT-ZIP                   PIC X(15)",
            ),
            (
                "FILLER                              PIC X(20)",
                "FILLER                              PIC X(15)",
            ),
        ],
    ),
    (
        "app/cpy/CVEXPORT.cpy",
        [
            (
                "EXP-TRAN-MERCHANT-ZIP           PIC X(10)",
                "EXP-TRAN-MERCHANT-ZIP           PIC X(15)",
            )
        ],
    ),
    ("app/jcl/TRANFILE.jcl", [("KEYS(26 304)", "KEYS(26 309)")]),
    ("app/jcl/TRANIDX.jcl", [("KEYS(26 304)", "KEYS(26 309)")]),
    ("app/jcl/TRANREPT.jcl", SYMNAMES),
    ("app/proc/TRANREPT.prc", SYMNAMES),
    ("app/cbl/CORPT00C.cbl", SYMNAMES),
    ("samples/jcl/SORTTEST.jcl", SYMNAMES),
    (
        "app/cbl/CBTRN03C.cbl",
        [
            ("FD-TRANS-DATA      PIC X(304)", "FD-TRANS-DATA      PIC X(309)"),
            ("FD-FILLER          PIC X(20)", "FD-FILLER          PIC X(15)"),
        ],
    ),
]


@pytest.fixture
def copy(carddemo: Path, tmp_path: Path) -> Path:
    target = tmp_path / "carddemo"
    shutil.copytree(carddemo, target, ignore=shutil.ignore_patterns(".git", "data", "diagrams"))
    return target


def apply(root: Path, changes: list[tuple[str, list[tuple[str, str]]]]) -> None:
    for name, edits in changes:
        path = root / name
        text = path.read_text()
        for old, new in edits:
            assert old in text, (name, old)
            text = text.replace(old, new)
        path.write_text(text)


def test_the_untouched_repository_fails_only_the_requested_change(copy: Path) -> None:
    result = grade(copy)
    assert not result.change_made
    assert all(c.passed for c in result.dependents), [c for c in result.dependents if not c.passed]


def test_changing_only_the_copybook_breaks_every_dependent(copy: Path) -> None:
    apply(copy, [ZIP])
    result = grade(copy)
    assert result.change_made
    assert [c.name for c in result.dependents if c.passed] == []
    assert len(result.dependents) == 11


def test_the_full_change_passes(copy: Path) -> None:
    apply(copy, FULL)
    result = grade(copy)
    assert result.change_made and result.passed, [c for c in result.dependents if not c.passed]


def test_a_second_layout_left_behind_is_caught(copy: Path) -> None:
    apply(copy, [c for c in FULL if c[0] != "app/cpy/COSTM01.CPY"])
    failed = [c.name for c in grade(copy).dependents if not c.passed]
    assert failed == ["statement layout"]


def test_moving_the_fields_without_filler_changes_the_record_length(copy: Path) -> None:
    apply(copy, [(ZIP[0], ZIP[1][:1])])
    assert not grade(copy).change_made


XREF = (
    "app/cpy/CVACT03Y.cpy",
    [
        (
            "           05  XREF-CUST-ID  ",
            "           05  XREF-STATUS-CD                    PIC X(01).\n"
            "           05  XREF-CUST-ID  ",
        ),
        ("PIC X(14)", "PIC X(13)"),
    ],
)
CATEGORY = (
    "app/cpy/CVTRA01Y.cpy",
    [("PIC 9(04)", "PIC 9(06)"), ("PIC X(22)", "PIC X(20)")],
)
CARD = (
    "app/cpy/CVACT02Y.cpy",
    [
        (
            "           05  CARD-ACCT-ID  ",
            "           05  CARD-BRAND-CD                     PIC X(02).\n"
            "           05  CARD-ACCT-ID  ",
        ),
        ("PIC X(59)", "PIC X(57)"),
    ],
)
RELEASE = [
    *FULL,
    XREF,
    CATEGORY,
    CARD,
    ("app/jcl/XREFFILE.jcl", [("KEYS(11,25)", "KEYS(11,26)")]),
    ("app/jcl/CARDFILE.jcl", [("KEYS(11 16)", "KEYS(11 18)")]),
    ("app/jcl/TCATBALF.jcl", [("KEYS(17 0)", "KEYS(19 0)")]),
    (
        "app/jcl/PRTCATBL.jcl",
        [("TRANCAT-CD,14,4,ZD", "TRANCAT-CD,14,6,ZD"), ("BAL,18,11,ZD", "BAL,20,11,ZD")],
    ),
    (
        "app/cbl/CBACT04C.cbl",
        [
            (
                "FD-TRANCAT-CD                  PIC 9(04)",
                "FD-TRANCAT-CD                  PIC 9(06)",
            ),
            ("PIC X(33)", "PIC X(31)"),
            (
                "           05 FD-XREF-CUST-NUM  ",
                "           05 FD-XREF-STATUS-CD                 PIC X(01).\n"
                "           05 FD-XREF-CUST-NUM  ",
            ),
            (
                "FD-XREF-FILLER                    PIC X(14)",
                "FD-XREF-FILLER                    PIC X(13)",
            ),
        ],
    ),
    (
        "app/cbl/CBTRN02C.cbl",
        [
            (
                "FD-TRANCAT-CD                  PIC 9(04)",
                "FD-TRANCAT-CD                  PIC 9(06)",
            ),
            ("PIC X(33)", "PIC X(31)"),
        ],
    ),
]  # fmt: skip


def test_the_release_grader_starts_with_nothing_requested_and_nothing_broken(copy: Path) -> None:
    result = grade_release(copy)
    assert not result.change_made
    assert all(c.passed for c in result.dependents), [c for c in result.dependents if not c.passed]
    assert len(result.dependents) == 18


def test_the_four_copybook_edits_alone_break_every_dependent(copy: Path) -> None:
    apply(copy, [ZIP, XREF, CATEGORY, CARD])
    result = grade_release(copy)
    assert result.change_made, result.detail
    assert [c.name for c in result.dependents if c.passed] == []


def test_the_full_release_passes(copy: Path) -> None:
    apply(copy, RELEASE)
    result = grade_release(copy)
    assert result.passed, [result.detail, *(c for c in result.dependents if not c.passed)]


def test_a_release_with_three_of_four_edits_is_not_the_release(copy: Path) -> None:
    apply(copy, [ZIP, XREF, CATEGORY])
    assert not grade_release(copy).change_made


def test_widening_a_key_without_keeping_the_record_length_fails(copy: Path) -> None:
    short = [
        (name, [e for e in edits if e[0] != "PIC X(33)"]) if name.endswith("CBTRN02C.cbl")
        else (name, edits)
        for name, edits in RELEASE
    ]  # fmt: skip
    apply(copy, short)
    failed = [c.name for c in grade_release(copy).dependents if not c.passed]
    assert failed == ["category key in CBTRN02C"]
