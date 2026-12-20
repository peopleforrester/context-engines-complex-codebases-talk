# ABOUTME: Grades the demo change from the files alone; it never reads the graph or a briefing.
# ABOUTME: Recomputes the byte layout after the change and compares every hardcoded position.
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from context_engine.extract.layout import parse_layout

COPYBOOK = "app/cpy/CVTRA05Y.cpy"
EXPORT = "app/cpy/CVEXPORT.cpy"
STATEMENT = "app/cpy/COSTM01.CPY"
SORT_JOB = "app/jcl/CREASTMT.JCL"


@dataclass(frozen=True)
class Check:
    """One dependent place: whether it agrees with the layout, and the numbers compared."""

    name: str
    file: str
    passed: bool
    detail: str


@dataclass
class Grade:
    change_made: bool
    detail: str
    dependents: list[Check] = field(default_factory=list)

    @property
    def caught(self) -> int:
        return sum(c.passed for c in self.dependents)

    @property
    def passed(self) -> bool:
        return self.change_made and self.caught == len(self.dependents)


def _layout(path: Path) -> dict[str, tuple[int, int]]:
    spans: dict[str, tuple[int, int]] = {}
    for f in parse_layout(path.read_text(errors="replace")):
        spans.setdefault(f.name, (f.start, f.length))
    return spans


def _search(path: Path, pattern: str) -> list[tuple[str, ...]]:
    """Groups of every match outside comment lines."""
    rows = [
        r
        for r in path.read_text(errors="replace").splitlines()
        if not r.startswith("//*") and not (len(r) > 6 and r[6] == "*")
    ]
    return [m.groups() for m in re.finditer(pattern, "\n".join(rows), re.I)]


def grade(root: Path) -> Grade:
    """Check the widened ZIP and every place that depends on the byte positions after it.

    Args:
        root: A CardDemo checkout after someone attempted the change.
    """
    spans = _layout(root / COPYBOOK)
    zip_length, record = spans["TRAN-MERCHANT-ZIP"][1], spans["TRAN-RECORD"][1]
    result = Grade(
        zip_length == 15 and record == 350,
        f"TRAN-MERCHANT-ZIP is {zip_length} bytes, the record is {record}",
    )
    card, stamp = spans["TRAN-CARD-NUM"][0], spans["TRAN-PROC-TS"][0]

    def expect(name: str, file: str, found: list[tuple[str, ...]], wanted: int) -> None:
        values = [int(g[0]) for g in found]
        result.dependents.append(
            Check(
                name,
                file,
                bool(values) and set(values) == {wanted},
                f"found {values}, layout says {wanted}",
            )
        )

    expect(
        "statement sort key", SORT_JOB, _search(root / SORT_JOB, r"SORT\s+FIELDS=\((\d+),16,"), card
    )
    result.dependents.append(_rebuilt_record(root, spans))
    result.dependents.append(_statement_layout(root, spans))
    for name in ("app/jcl/TRANFILE.jcl", "app/jcl/TRANIDX.jcl"):
        expect(
            f"timestamp index in {Path(name).name}",
            name,
            _search(root / name, r"KEYS\s*\(\s*26[\s,]+(\d+)\s*\)"),
            stamp - 1,
        )
    for name in (
        "app/jcl/TRANREPT.jcl",
        "app/proc/TRANREPT.prc",
        "app/cbl/CORPT00C.cbl",
        "samples/jcl/SORTTEST.jcl",
    ):
        cards = _search(root / name, r"TRAN-CARD-NUM,(\d+),16")
        stamps = _search(root / name, r"TRAN-PROC-DT,(\d+),10")
        found = [int(g[0]) for g in cards + stamps]
        result.dependents.append(
            Check(
                f"report positions in {Path(name).name}",
                name,
                found == [card, stamp],
                f"found {found}, layout says {[card, stamp]}",
            )
        )
    declared = _layout(root / "app/cbl/CBTRN03C.cbl").get("FD-TRAN-PROC-TS", (0, 0))[0]
    result.dependents.append(
        Check(
            "record declared in CBTRN03C",
            "app/cbl/CBTRN03C.cbl",
            declared == stamp,
            f"found {declared}, layout says {stamp}",
        )
    )
    exported = _layout(root / EXPORT).get("EXP-TRAN-MERCHANT-ZIP", (0, 0))[1]
    result.dependents.append(
        Check(
            "export layout",
            EXPORT,
            exported >= zip_length,
            f"the export holds {exported} bytes of a {zip_length}-byte ZIP",
        )
    )
    return result


def _same_span(
    name: str, file: str, found: tuple[int, int], wanted: tuple[int, int], size: int, record: int
) -> Check:
    """A record declared by hand: the field's position and the record's length must both agree."""
    return Check(
        name,
        file,
        found == wanted and size == record,
        f"found {found} in {size} bytes, layout says {wanted} in {record}",
    )


def grade_release(root: Path) -> Grade:
    """Check the four record changes of the release task and their 18 dependents.

    Args:
        root: A CardDemo checkout after someone attempted the release.
    """
    first = grade(root)
    xref = _layout(root / "app/cpy/CVACT03Y.cpy")
    category = _layout(root / "app/cpy/CVTRA01Y.cpy")
    card = _layout(root / "app/cpy/CVACT02Y.cpy")
    none = (0, 0)
    made = {
        "merchant ZIP": first.change_made,
        "cross-reference status": xref.get("XREF-STATUS-CD") == (17, 1)
        and xref["XREF-ACCT-ID"][0] == 27
        and xref["CARD-XREF-RECORD"][1] == 50,
        "category code": category["TRANCAT-CD"] == (14, 6)
        and category["TRAN-CAT-BAL"][0] == 20
        and category["TRAN-CAT-BAL-RECORD"][1] == 50,
        "card brand": card.get("CARD-BRAND-CD") == (17, 2)
        and card["CARD-ACCT-ID"][0] == 19
        and card["CARD-RECORD"][1] == 150,
    }
    missing = [name for name, done in made.items() if not done]
    checks = list(first.dependents)

    def key(name: str, file: str, pattern: str, wanted: int) -> None:
        found = [int(g[0]) for g in _search(root / file, pattern)]
        checks.append(Check(name, file, found == [wanted], f"found {found}, layout says {wanted}"))

    account = r"KEYS\s*\(\s*11[\s,]+(\d+)\s*\)"
    key(
        "account index on the cross-reference",
        "app/jcl/XREFFILE.jcl",
        account,
        xref["XREF-ACCT-ID"][0] - 1,
    )
    key(
        "account index on the card file",
        "app/jcl/CARDFILE.jcl",
        account,
        card["CARD-ACCT-ID"][0] - 1,
    )
    code, balance = category["TRANCAT-CD"], category["TRAN-CAT-BAL"]
    key(
        "category file key length",
        "app/jcl/TCATBALF.jcl",
        r"KEYS\s*\(\s*(\d+)[\s,]+0\s*\)",
        sum(code) - 1,
    )
    report = "app/jcl/PRTCATBL.jcl"
    cards = _search(root / report, r"TRANCAT-CD,(\d+),(\d+)")
    cards += _search(root / report, r"TRAN-CAT-BAL,(\d+),(\d+)")
    found = [(int(a), int(b)) for a, b in cards]
    checks.append(
        Check(
            "category report positions",
            report,
            found == [code, balance],
            f"found {found}, layout says {[code, balance]}",
        )
    )
    interest, posting = "app/cbl/CBACT04C.cbl", "app/cbl/CBTRN02C.cbl"
    declared = _layout(root / interest)
    checks.append(
        _same_span(
            "cross-reference declared in CBACT04C",
            interest,
            declared.get("FD-XREF-ACCT-ID", none),
            xref["XREF-ACCT-ID"],
            declared.get("FD-XREFFILE-REC", none)[1],
            xref["CARD-XREF-RECORD"][1],
        )
    )
    for file in (interest, posting):
        declared = _layout(root / file)
        checks.append(
            _same_span(
                f"category key in {Path(file).stem}",
                file,
                declared.get("FD-TRANCAT-CD", none),
                code,
                declared.get("FD-TRAN-CAT-BAL-RECORD", none)[1],
                category["TRAN-CAT-BAL-RECORD"][1],
            )
        )
    detail = f"not made as asked: {', '.join(missing)}" if missing else "all four changes made"
    return Grade(not missing, detail, checks)


def _output_map(root: Path) -> dict[int, int]:
    """For each output byte of the statement sort, the input byte it is copied from."""
    found = _search(root / SORT_JOB, r"OUTREC\s+FIELDS=\(([^)]*)\)")
    copied: dict[int, int] = {}
    if not found:
        return copied
    position = 1
    for column, start, length in re.findall(r"(?:(\d+):)?(\d+),(\d+)", found[0][0]):
        position = int(column) if column else position
        for i in range(int(length)):
            copied[position + i] = int(start) + i
        position += int(length)
    return copied


def _rebuilt_record(root: Path, spans: dict[str, tuple[int, int]]) -> Check:
    """The sort must still carry the card number first and every field up to the timestamps."""
    copied = _output_map(root)
    card, stamp = spans["TRAN-CARD-NUM"][0], spans["TRAN-PROC-TS"][0]
    lead = [copied.get(i + 1) for i in range(16)] == [card + i for i in range(16)]
    carried = set(copied.values())
    # The original job drops the last 2 bytes of the processing timestamp, so 24 are expected.
    missing = [b for b in range(1, stamp + 24) if b not in carried]
    return Check(
        "statement record rebuild",
        SORT_JOB,
        lead and not missing,
        f"card number first: {lead}; input bytes not carried: {len(missing)}",
    )


def _statement_layout(root: Path, spans: dict[str, tuple[int, int]]) -> Check:
    """Each statement field must sit where the sort put the matching transaction field."""
    copied = _output_map(root)
    wrong = []
    for name, (start, length) in _layout(root / STATEMENT).items():
        twin = spans.get("TRAN-" + name.removeprefix("TRNX-"))
        if not name.startswith("TRNX-") or twin is None or name == "TRNX-RECORD":
            continue
        if copied.get(start) != twin[0] or length != twin[1]:
            wrong.append(name)
    return Check(
        "statement layout",
        STATEMENT,
        not wrong,
        f"fields out of place: {', '.join(wrong) or 'none'}",
    )
