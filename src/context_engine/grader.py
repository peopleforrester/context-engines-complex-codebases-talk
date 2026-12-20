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


USER_ROW = re.compile(r"^((?:ADMIN|USER)\d{3,4}.*)$", re.M)


def _layout_under(path: Path, group: str) -> dict[str, tuple[int, int]]:
    """Fields of one group, with positions counted from the start of that group."""
    out: dict[str, tuple[int, int]] = {}
    base = last = level = 0
    for f in parse_layout(path.read_text(errors="replace")):
        if f.name == group and not out:
            base, last, level = f.start, f.start + f.length - 1, f.level
            out[f.name] = (1, f.length)
        elif out:
            if f.level <= level or f.start > last:
                break
            out.setdefault(f.name, (f.start - base + 1, f.length))
    return out


def _user_rows(root: Path, name: str, fields: dict[str, tuple[int, int]]) -> Check:
    """Each user typed into a job must have the password and type where the layout puts them."""
    rows = [r.ljust(80) for r in USER_ROW.findall((root / name).read_text(errors="replace"))]

    def cut(row: str, field_name: str) -> str:
        start, length = fields.get(field_name, (1, 0))
        return row[start - 1 : start - 1 + length]

    right = [
        r
        for r in rows
        if cut(r, "SEC-USR-PWD") == "PASSWORD"
        and cut(r, "SEC-USR-TYPE") == ("A" if r.startswith("ADMIN") else "U")
        and not cut(r, "SEC-USR-DEPT-CD").strip()
    ]
    return Check(
        f"user rows in {Path(name).name}",
        name,
        len(rows) == 10 and len(right) == 10,
        f"{len(right)} of {len(rows)} rows match the layout",
    )


def _picture_size(path: Path, name: str) -> int:
    """Bytes of the one PIC X field with this name, wherever it is declared."""
    found = _search(path, rf"\b{name}\s+PIC\s+X\((\d+)\)")
    return int(found[0][0]) if len(found) == 1 else 0


def _update_screen(root: Path, wanted: int) -> Check:
    """The ID field on the update screen holds the whole ID and meets no other field."""
    name = "app/bms/COACTUP.bms"
    text = re.sub(r"\s*-\s*\n\s+", "", (root / name).read_text(errors="replace"))
    spans = []
    length = start = 0
    for row in text.splitlines():
        size = re.search(r"DFHMDF.*\bLENGTH=(\d+)", row)
        place = re.search(r"DFHMDF.*\bPOS=\((\d+),(\d+)\)", row)
        if not size or not place:
            continue
        at = (int(place.group(1)) - 1) * 80 + int(place.group(2))
        if row.startswith("ACSGOVT "):
            length, start = int(size.group(1)), at
        else:
            spans.append((at, at + int(size.group(1))))
    # A field takes its attribute byte at POS and its characters after it.
    clear = all(last < start or first > start + length for first, last in spans)
    return Check(
        "ID on the update screen",
        name,
        length >= wanted and clear,
        f"{length} characters, overlaps another field: {not clear}",
    )


def grade_unseen(root: Path) -> Grade:
    """Check the three changes nobody tuned the engine for, and their 11 dependents.

    The list comes from measure/unseen-change.yaml, written from the CardDemo source alone.
    """
    none = (0, 0)
    customer = _layout(root / "app/cpy/CVCUS01Y.cpy")
    group = _layout(root / "app/cpy/CVTRA02Y.cpy")
    user = _layout(root / "app/cpy/CSUSR01Y.cpy")
    asked = {
        "CUST-GOVT-ISSUED-ID": customer.get("CUST-GOVT-ISSUED-ID") == (289, 25)
        and customer["CUSTOMER-RECORD"][1] == 500,
        "DIS-ACCT-GROUP-ID": group.get("DIS-ACCT-GROUP-ID") == (1, 12)
        and group["DIS-GROUP-RECORD"][1] == 50,
        "SEC-USR-DEPT-CD": user.get("SEC-USR-DEPT-CD") == (49, 4)
        and user["SEC-USER-DATA"][1] == 80,
    }
    missing = [name for name, made in asked.items() if not made]
    identity = customer.get("CUST-GOVT-ISSUED-ID", none)[1]
    checks: list[Check] = []

    def check(name: str, file: str, passed: bool, detail: str) -> None:
        checks.append(Check(name, file, passed, detail))

    statement = "app/cbl/CBSTM03A.CBL"
    uses_first = bool(_search(root / statement, r"(COPY\s+CVCUS01Y)"))
    second = {} if uses_first else _layout(root / "app/cpy/CUSTREC.cpy")
    score = second.get("CUST-FICO-CREDIT-SCORE", none)
    check(
        "second customer copybook",
        "app/cpy/CUSTREC.cpy",
        uses_first
        or (
            second.get("CUST-GOVT-ISSUED-ID") == customer.get("CUST-GOVT-ISSUED-ID")
            and score == customer.get("CUST-FICO-CREDIT-SCORE")
            and second["CUSTOMER-RECORD"][1] == 500
        ),
        f"credit score at {score}, layout says {customer.get('CUST-FICO-CREDIT-SCORE')}",
    )
    online = "app/cbl/COACTUPC.cbl"
    update = _layout_under(root / online, "CUST-UPDATE-RECORD")
    found = (
        update.get("CUST-UPDATE-GOVT-ISSUED-ID", none),
        update.get("CUST-UPDATE-FICO-CREDIT-SCORE", none),
        update.get("CUST-UPDATE-RECORD", none)[1],
    )
    wanted = (
        customer.get("CUST-GOVT-ISSUED-ID", none),
        customer.get("CUST-FICO-CREDIT-SCORE", none),
        500,
    )
    check(
        "customer record rewritten by COACTUPC",
        online,
        found == wanted,
        f"found {found}, layout says {wanted}",
    )
    for label in ("OLD", "NEW"):
        size = _picture_size(root / online, f"ACUP-{label}-CUST-GOVT-ISSUED-ID")
        check(f"{label.lower()} ID held by COACTUPC", online, size >= identity, f"{size} bytes")
    checks.append(_update_screen(root, identity))
    screen = "app/cpy-bms/COACTUP.CPY"
    sizes = [_picture_size(root / screen, f"ACSGOVT{side}") for side in "IO"]
    check("ID in the screen copybook", screen, min(sizes) >= identity, f"{sizes} bytes")
    exported = _layout_under(root / EXPORT, "EXPORT-CUSTOMER-DATA")
    held = exported.get("EXP-CUST-GOVT-ISSUED-ID", none)[1]
    whole = exported.get("EXPORT-CUSTOMER-DATA", none)[1]
    check("ID in the export", EXPORT, held >= identity and whole == 460, f"{held} bytes of {whole}")
    key = sum(group.get("DIS-TRAN-CAT-CD", none)) - 1
    job = "app/jcl/DISCGRP.jcl"
    keys = [int(g[0]) for g in _search(root / job, r"KEYS\s*\(\s*(\d+)[\s,]+0\s*\)")]
    check("rate file key length", job, keys == [key], f"found {keys}, layout says {key}")
    interest = "app/cbl/CBACT04C.cbl"
    declared = _layout(root / interest)
    rate = declared.get("FD-DISCGRP-KEY", none), declared.get("FD-DISCGRP-REC", none)[1]
    check(
        "rate key in CBACT04C",
        interest,
        declared.get("FD-DIS-ACCT-GROUP-ID") == group.get("DIS-ACCT-GROUP-ID")
        and rate == ((1, key), 50),
        f"key and record {rate}, layout says {((1, key), 50)}",
    )
    for name in ("app/jcl/DUSRSECJ.jcl", "app/jcl/ESDSRRDS.jcl"):
        checks.append(_user_rows(root, name, user))
    detail = f"not made as asked: {', '.join(missing)}" if missing else "all three changes made"
    return Grade(not missing, detail, checks)
