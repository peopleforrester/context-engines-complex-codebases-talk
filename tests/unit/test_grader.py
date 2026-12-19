# ABOUTME: The grader reads only files: it fails the half-done change and passes the full one.
# ABOUTME: The full change is written out here, so a reader can see what "done" means.
import shutil
from pathlib import Path

import pytest

from context_engine.grader import grade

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
