# ABOUTME: Parses JCL jobs and procedures into steps, dataset bindings and control statements.
# ABOUTME: Finds the byte offsets that sort steps and index definitions hardcode.
from __future__ import annotations

import itertools
import re
from collections.abc import Callable
from dataclasses import dataclass, field

STATEMENT = re.compile(r"^//(\S*)\s+(\S+)\s*(.*)$")
DSN = re.compile(r"\bDSN(?:AME)?=([^,\s]+)", re.I)
UTILITIES = {"SORT", "DFSORT", "ICEMAN", "SYNCSORT"}


@dataclass(frozen=True)
class Offset:
    """A byte range written as a number in a control statement. Start counts from 1."""

    start: int
    length: int
    line: int
    text: str
    label: str = ""


@dataclass
class DD:
    name: str
    datasets: list[str]
    disposition: str
    line: int
    data: list[tuple[int, str]] = field(default_factory=list)


@dataclass
class Step:
    name: str
    program: str
    proc: str
    parm: str
    line: int
    dds: list[DD] = field(default_factory=list)

    def dd(self, name: str) -> DD | None:
        return next((d for d in self.dds if d.name == name), None)

    def control(self, name: str) -> list[tuple[int, str]]:
        dd = self.dd(name)
        return dd.data if dd else []


@dataclass
class Cluster:
    """A VSAM definition: its key, its record size, and the base it indexes if any."""

    name: str
    base: str
    key_length: int
    key_offset: int
    key_line: int
    key_text: str
    record_length: int
    line: int


def dataset_name(raw: str) -> str:
    """Normalize a DSN: drop quotes, generation numbers and member names."""
    name = re.sub(r"\(.*$", "", raw.strip("'\""))
    ignored = name.startswith(("*", "&")) or name.upper() == "NULLFILE"
    return "" if ignored or not name else name.upper().rstrip(".")


def _operands(text: str) -> str:
    """Operand field of a statement: everything up to the first blank outside quotes."""
    quoted = False
    for i, ch in enumerate(text):
        if ch == "'":
            quoted = not quoted
        elif ch == " " and not quoted:
            return text[:i]
    return text


def parse(text: str) -> list[Step]:
    """Parse the steps of a job or procedure, with in-stream data attached to its DD."""
    steps: list[Step] = []
    current: DD | None = None
    instream = False
    rows = text.splitlines()
    i = 0
    while i < len(rows):
        raw, line = rows[i][:72].rstrip(), i + 1
        i += 1
        if instream and not raw.startswith(("//", "/*")):
            if current is not None:
                current.data.append((line, raw))
            continue
        if raw.startswith("/*"):
            instream = False
            continue
        if raw.startswith("//*") or not raw.startswith("//"):
            continue
        instream = False
        match = STATEMENT.match(raw)
        if not match:
            continue
        name, operation, rest = match.groups()
        operands = _operands(rest)
        while operands.endswith(",") and i < len(rows):
            follow = rows[i][:72].rstrip()
            i += 1
            if follow.startswith("//*"):
                continue
            if not follow.startswith("// "):
                i -= 1
                break
            operands += _operands(follow[2:].strip())
        if operation.upper() == "EXEC":
            program = re.search(r"\bPGM=([\w$#@]+)", operands, re.I)
            proc = re.search(r"\bPROC=([\w$#@]+)", operands, re.I)
            positional = re.match(r"([\w$#@]+)(?:,|$)", operands)
            parm = re.search(r"\bPARM=('[^']*'|\([^)]*\)|[^,]+)", operands, re.I)
            called = proc or (positional if not program else None)
            steps.append(
                Step(
                    name.upper(),
                    program.group(1).upper() if program else "",
                    called.group(1).upper() if called else "",
                    parm.group(1).strip("'") if parm else "",
                    line,
                )
            )
            current = None
        elif operation.upper() == "DD" and steps:
            disposition = re.search(r"\bDISP=\(?([A-Z]*)", operands, re.I)
            found = [dataset_name(d) for d in DSN.findall(operands)]
            member = re.search(r"\bDSN(?:AME)?=[^,\s]*\((\w+)\)", operands, re.I)
            if name:
                current = DD(
                    name.upper(),
                    [d for d in found if d],
                    disposition.group(1).upper() if disposition else "",
                    line,
                )
                steps[-1].dds.append(current)
            elif current is not None:
                current.datasets += [d for d in found if d]
            if member and current is not None and not member.group(1).isdigit():
                current.data.append((line, f"@MEMBER {member.group(1).upper()}"))
            instream = bool(re.match(r"(\*|DATA)(,|$)", operands))
    return steps


def expand(steps: list[Step], procedures: dict[str, list[Step]]) -> list[Step]:
    """Replace each call to a known procedure with its steps, applying `STEP.DD` overrides."""
    out: list[Step] = []
    for step in steps:
        body = procedures.get(step.proc)
        if body is None:
            out.append(step)
            continue
        for inner in body:
            merged = {d.name: d for d in inner.dds}
            for dd in step.dds:
                owner, _, short = dd.name.rpartition(".")
                if not owner or owner == inner.name:
                    merged[short] = DD(short, dd.datasets, dd.disposition, dd.line, dd.data)
            out.append(
                Step(
                    f"{step.name}.{inner.name}",
                    inner.program,
                    inner.proc,
                    inner.parm,
                    step.line,
                    list(merged.values()),
                )
            )
    return out


def sort_offsets(step: Step) -> list[Offset]:
    """Byte ranges a sort step hardcodes in SYMNAMES, SORT, INCLUDE, OMIT, INREC and OUTREC."""
    if step.program not in UTILITIES:
        return []
    out: list[Offset] = []
    for line, text in step.control("SYMNAMES"):
        symbol = re.match(r"\s*([\w-]+),(\d+),(\d+)\b", text)
        if symbol:
            out.append(
                Offset(
                    int(symbol.group(2)), int(symbol.group(3)), line, text.strip(), symbol.group(1)
                )
            )
    for line, text in step.control("SYSIN"):
        match = re.search(r"\b(SORT|MERGE|INCLUDE|OMIT|INREC|OUTREC|SUM)\b.*?=\((.*)", text)
        if not match:
            continue
        body = re.sub(r"[CX]'[^']*'", "", match.group(2))
        pattern = (
            r"(?:^|,|:)(\d+),(\d+)(?=[,)]|$)"
            if match.group(1) in ("INREC", "OUTREC")
            else r"(?:^|,|\()(\d+),(\d+),(?:CH|ZD|PD|BI|FI|AC)\b"
        )
        out += [Offset(int(a), int(b), line, text.strip()) for a, b in re.findall(pattern, body)]
    return out


def rewrites_record(step: Step) -> bool:
    """Whether a sort step changes the record layout rather than copying it."""
    return any(re.search(r"\b(OUTREC|INREC|OUTFIL)\b", t) for _, t in step.control("SYSIN"))


def _joined(control: list[tuple[int, str]]) -> str:
    """IDCAMS statements as one string, with each line tagged so positions map back."""
    return "\n".join(
        f"{text.rstrip().removesuffix('-').rstrip()}\x00{line}" for line, text in control
    )


def _line_at(tagged: str, position: int) -> int:
    end = tagged.index("\x00", position)
    stop = tagged.find("\n", end)
    return int(tagged[end + 1 : stop if stop != -1 else None])


def clusters(control: list[tuple[int, str]]) -> list[Cluster]:
    """VSAM clusters and alternate indexes defined by IDCAMS control statements."""
    tagged = _joined(control)
    out: list[Cluster] = []
    starts = [m.start() for m in re.finditer(r"\bDEFINE\b", tagged, re.I)] + [len(tagged)]
    for begin, end in itertools.pairwise(starts):
        block = tagged[begin:end]
        if not re.match(r"DEFINE\s+(?:\x00\d+\s+)?(CLUSTER|AIX|ALTERNATEINDEX)\b", block, re.I):
            continue
        name = re.search(r"NAME\s*\(\s*([\w.$#@]+)\s*\)", block, re.I)
        keys = re.search(r"KEYS\s*\(\s*(\d+)[\s,]+(\d+)\s*\)", block, re.I)
        size = re.search(r"RECORDSIZE\s*\(\s*\d+[\s,]+(\d+)\s*\)", block, re.I)
        base = re.search(r"RELATE\s*\(\s*([\w.$#@]+)\s*\)", block, re.I)
        if not name:
            continue
        key_line = _line_at(tagged, begin + keys.start()) if keys else 0
        out.append(
            Cluster(
                name.group(1).upper(),
                base.group(1).upper() if base else "",
                int(keys.group(1)) if keys else 0,
                int(keys.group(2)) if keys else 0,
                key_line,
                keys.group() if keys else "",
                int(size.group(1)) if size else 0,
                _line_at(tagged, begin),
            )
        )
    return out


def copies(step: Step, member: Callable[[str], str]) -> list[tuple[str, str]]:
    """Dataset pairs a utility step copies byte for byte or rewrites, as (from, to)."""

    def names(dd_name: str) -> list[str]:
        dd = step.dd(dd_name)
        return dd.datasets if dd else []

    if step.program in UTILITIES:
        return [(a, b) for a in names("SORTIN") for b in names("SORTOUT")]
    if step.program == "IEBGENER":
        return [(a, b) for a in names("SYSUT1") for b in names("SYSUT2")]
    if step.program != "IDCAMS":
        return []
    text = ""
    for _, row in step.control("SYSIN"):
        text += " " + (member(row.split()[1]) if row.startswith("@MEMBER ") else row)
    pairs: list[tuple[str, str]] = []
    for match in re.finditer(
        r"\bREPRO\b([^;]*?)(?=\bREPRO\b|\bIF\b|\bDEFINE\b|$)", text, re.I | re.S
    ):
        body = match.group(1)
        sides: list[list[str]] = []
        for file_word, set_word in (
            ("INFILE|IFILE", "INDATASET|IDS"),
            ("OUTFILE|OFILE", "OUTDATASET|ODS"),
        ):
            by_dd = re.search(rf"\b(?:{file_word})\s*\(\s*(\w+)", body, re.I)
            by_name = re.search(rf"\b(?:{set_word})\s*\(\s*([\w.$#@]+)", body, re.I)
            sides.append(
                names(by_dd.group(1).upper())
                if by_dd
                else [dataset_name(by_name.group(1))]
                if by_name
                else []
            )
        pairs += [(a, b) for a in sides[0] for b in sides[1]]
    return pairs


def hosted_program(step: Step) -> str:
    """The application program a step runs, looking inside Db2 and IMS batch launchers."""
    if step.program in ("IKJEFT01", "IKJEFT1A", "IKJEFT1B"):
        for _, text in step.control("SYSTSIN"):
            found = re.search(r"\bRUN\s+PROGRAM\s*\(\s*(\w+)", text, re.I)
            if found:
                return found.group(1).upper()
    if step.program == "DFSRRC00":
        parts = step.parm.strip("()'").split(",")
        if len(parts) > 1:
            return parts[1].strip("'").upper()
    return step.program
