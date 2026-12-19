# ABOUTME: Extracts what one COBOL program depends on: copybooks, calls, files, tables, screens.
# ABOUTME: Resolves program and file names held in variables by following VALUE and MOVE.
from __future__ import annotations

import re
from dataclasses import dataclass, field

from context_engine.extract.layout import parse_layout
from context_engine.extract.source import code_lines, statements

NAME = r"[A-Z0-9][\w-]*"
CICS_FILE = {"READ", "READNEXT", "READPREV", "STARTBR", "WRITE", "REWRITE", "DELETE"}


@dataclass(frozen=True)
class Link:
    """A reference from a program to something else, with the line that makes it.

    `via` names the variable when the target was found by following it. Such a target is a
    candidate: it counts only if an artifact by that name exists.
    """

    kind: str
    target: str
    line: int
    via: str = ""


@dataclass(frozen=True)
class Dynamic:
    """A transfer or screen whose name sits in a variable."""

    kind: str
    argument: str
    line: int


@dataclass
class FileUse:
    """How a program uses one file, and the record it moves the data through."""

    name: str
    line: int
    reads: bool = False
    writes: bool = False
    records: set[str] = field(default_factory=set)


@dataclass
class Program:
    name: str
    links: list[Link]
    batch_files: dict[str, FileUse]
    cics_files: dict[str, FileUse]
    dynamic: list[Dynamic]


def constants(text: str) -> dict[str, set[str]]:
    """Values a data item can hold: its VALUE clause and every literal moved to it."""
    out: dict[str, set[str]] = {}
    for _, statement in statements(text):
        entry = re.match(
            rf"\d\d\s+({NAME})\b.*?\bVALUE\s+(?:IS\s+)?'([^']*)'", statement, re.I | re.S
        )
        if entry:
            out.setdefault(entry.group(1).upper(), set()).add(entry.group(2).strip())
    return out


def _moves(text: str) -> list[tuple[str, str]]:
    body = " ".join(code for _, code in code_lines(text))
    pairs = re.findall(
        rf"\bMOVE\s+('[^']*'|{NAME})\s+TO\s+((?:{NAME}\s*(?:\([^)]*\))?\s*)+)", body, re.I
    )
    return [(src, target.upper()) for src, targets in pairs for target in re.findall(NAME, targets)]


def field_moves(text: str) -> list[tuple[str, str, int]]:
    """Every MOVE from one data item to another, as (source, target, line)."""
    out = []
    for line, statement in statements(text):
        for match in re.finditer(
            rf"\bMOVE\s+({NAME})(?:\s+OF\s+{NAME})?\s+TO\s+({NAME})", statement, re.I
        ):
            out.append((match.group(1).upper(), match.group(2).upper(), line, match.start()))
    located = []
    rows = text.splitlines()
    for source, target, line, _ in out:
        wanted = re.compile(rf"\bMOVE\s+{re.escape(source)}\b", re.I)
        at = next(
            (
                n
                for n in range(line, min(line + 200, len(rows)) + 1)
                if wanted.search(rows[n - 1][7:72])
                and re.search(rf"\b{re.escape(target)}\b", " ".join(rows[n - 1 : n + 1]), re.I)
            ),
            line,
        )
        located.append((source, target, at))
    return located


def resolve(name: str, text: str, known: dict[str, set[str]], depth: int = 0) -> set[str]:
    """Every literal a variable may hold, following moves from other variables."""
    name = name.upper()
    found = set(known.get(name, set()))
    if depth < 3:
        for src, target in _moves(text):
            if target != name:
                continue
            if src.startswith("'"):
                found.add(src.strip("'").strip())
            elif src.upper() != name:
                found |= resolve(src, text, known, depth + 1)
    return {v for v in found if v}


def _blocks(text: str, word: str) -> list[tuple[int, str]]:
    """EXEC blocks of one kind as (first line, body)."""
    out: list[tuple[int, str]] = []
    start, parts = 0, ""
    for line, code in code_lines(text):
        if not parts and re.search(rf"\bEXEC\s+{word}\b", code, re.I):
            start, parts = line, " "
        if parts:
            parts += " " + code.strip()
            if re.search(r"\bEND-EXEC\b", code, re.I):
                out.append((start, parts))
                parts = ""
    return out


def _argument(body: str, *words: str) -> str:
    """Text inside WORD( ... ), allowing one nested pair of parentheses."""
    for word in words:
        found = re.search(rf"\b{word}\s*\(((?:[^()]|\([^()]*\))*)\)", body, re.I)
        if found:
            return found.group(1).strip()
    return ""


def parse_program(name: str, text: str, copybooks: dict[str, str]) -> Program:
    """Extract one program's references.

    Args:
        name: Program name, from the file name.
        text: The source file.
        copybooks: Text of every copybook by name, used to resolve menu tables and constants.
    """
    links: list[Link] = []
    copied: list[str] = []
    for line, code in code_lines(text):
        copy = re.match(rf"\s*COPY\s+['\"]?({NAME})", code, re.I)
        if copy:
            copied.append(copy.group(1).upper())
            links.append(Link("COPIES", copied[-1], line))
        for literal, variable in re.findall(rf"\bCALL\s+(?:'([^']+)'|({NAME}))", code, re.I):
            targets = {literal} if literal else resolve(variable, text, constants(text))
            links += [Link("CALLS", t.strip().upper(), line) for t in sorted(targets)]

    known = constants(text)
    for book in copied:
        for item, values in constants(copybooks.get(book, "")).items():
            known.setdefault(item, set()).update(values)

    cics_files: dict[str, FileUse] = {}
    dynamic: list[Dynamic] = []
    for line, body in _blocks(text, "CICS"):
        verb = re.search(r"\bEXEC\s+CICS\s+(\w+)", body, re.I)
        command = verb.group(1).upper() if verb else ""
        if command in ("XCTL", "LINK"):
            argument = _argument(body, "PROGRAM")
            via = "" if argument.startswith("'") else argument
            if via:
                dynamic.append(Dynamic("TRANSFERS_TO", via, line))
            links += [
                Link("TRANSFERS_TO", t, line, via)
                for t in sorted(_programs(argument, text, known, copied, copybooks))
            ]
        elif command in CICS_FILE:
            argument = _argument(body, "DATASET", "FILE")
            names = (
                {argument.strip("'")}
                if argument.startswith("'")
                else resolve(argument, text, known)
            )
            for file_name in names:
                use = cics_files.setdefault(file_name.upper(), FileUse(file_name.upper(), line))
                use.writes |= command in ("WRITE", "REWRITE", "DELETE")
                use.reads |= command not in ("WRITE", "REWRITE", "DELETE")
                record = _argument(body, "INTO", "FROM")
                if record:
                    use.records.add(record.upper())
        if command in ("SEND", "RECEIVE"):
            argument = _argument(body, "MAPSET")
            via = "" if argument.startswith("'") else argument
            if via:
                dynamic.append(Dynamic("SHOWS", via, line))
            names = (
                {argument.strip("'")}
                if argument.startswith("'")
                else resolve(argument, text, known)
            )
            links += [Link("SHOWS", n.upper(), line, via) for n in sorted(names)]

    for line, body in _blocks(text, "SQL"):
        include = re.search(r"\bINCLUDE\s+(\w+)", body, re.I)
        if include and include.group(1).upper() != "SQLCA":
            links.append(Link("COPIES", include.group(1).upper(), line))
        for table in re.findall(
            r"\b(?:FROM|INTO|UPDATE|JOIN)\s+([A-Z_]\w*\.[A-Z_]\w*)", body, re.I
        ):
            links.append(Link("QUERIES", table.upper().split(".")[-1], line))

    return Program(name, _unique(links), _batch_files(text), cics_files, dynamic)


def _programs(
    argument: str,
    text: str,
    known: dict[str, set[str]],
    copied: list[str],
    copybooks: dict[str, str],
) -> set[str]:
    """Program names a transfer may reach; a subscripted name is a table in a copybook."""
    if argument.startswith("'"):
        return {argument.strip("'").strip().upper()}
    base = re.split(r"\s*\(", argument)[0]
    if "(" in argument:
        for book in copied:
            source = copybooks.get(book, "")
            if re.search(rf"\b{re.escape(base)}\b", source, re.I):
                literals = re.findall(r"'([A-Z][A-Z0-9]{7})'", source)
                return {v.upper() for v in literals}
    return {v.upper() for v in resolve(base, text, known) if re.fullmatch(r"[A-Z][A-Z0-9]{3,7}", v)}


def embedded_jcl(text: str) -> list[tuple[int, str]]:
    """JCL a program carries in literals to submit a job itself, as (source line, card)."""
    cards = []
    for line, code in code_lines(text):
        card = re.fullmatch(r"\s*(\"[^\"]*\"|'[^']*')\.?", code)
        if card:
            cards.append((line, card.group(1)[1:-1]))
    jcl = [i for i, (_, card) in enumerate(cards) if card.startswith(("//", "/*"))]
    if not any(re.match(r"//\S*\s+EXEC\b", cards[i][1]) for i in jcl):
        return []
    return cards[jcl[0] : jcl[-1] + 1]


def record_boundaries(text: str) -> dict[str, list[tuple[int, int, int, str]]]:
    """Field positions a program declares by hand inside its FD records, by DD name.

    Only fields between the first and the last are positions into the middle of the record; the
    last one is usually the remainder. Each is (start, length, line, declaration).
    """
    rows = text.splitlines()
    out: dict[str, list[tuple[int, int, int, str]]] = {}
    dd_of, current, sources = {}, "", {}
    for line, statement in statements(text):
        select = re.search(rf"\bSELECT\s+({NAME})\s+ASSIGN\s+(?:TO\s+)?({NAME})", statement, re.I)
        if select:
            dd_of[select.group(1).upper()] = select.group(2).upper().split("-")[-1]
        fd = re.match(rf"(?:FD|SD)\s+({NAME})", statement, re.I)
        if fd:
            current = fd.group(1).upper()
        if re.match(r"(WORKING-STORAGE|LINKAGE|PROCEDURE)\b", statement, re.I):
            break
        if current:
            sources[line] = current
    end = max(sources, default=0)
    for item in parse_layout("\n".join(rows[:end])):
        owner = dd_of.get(sources.get(item.line, ""), "")
        if owner and item.level > 1 and item.start > 1 and item.picture:
            out.setdefault(owner, []).append(
                (item.start, item.length, item.line, " ".join(rows[item.line - 1][7:72].split()))
            )
    return {dd: found[:-1] for dd, found in out.items() if len(found) > 1}


def _batch_files(text: str) -> dict[str, FileUse]:
    """Batch file use by DD name, from SELECT, OPEN, READ INTO and WRITE FROM."""
    dd_of: dict[str, str] = {}
    files: dict[str, FileUse] = {}
    record_owner: dict[str, str] = {}
    current = ""
    for line, statement in statements(text):
        select = re.search(
            rf"\bSELECT\s+(?:OPTIONAL\s+)?({NAME})\s+ASSIGN\s+(?:TO\s+)?({NAME})", statement, re.I
        )
        if select:
            dd = select.group(2).upper().split("-")[-1]
            dd_of[select.group(1).upper()] = dd
            files[dd] = FileUse(dd, line)
        fd = re.match(rf"FD\s+({NAME})", statement, re.I)
        if fd:
            current = fd.group(1).upper()
        record = re.match(rf"01\s+({NAME})", statement, re.I)
        if record and current:
            record_owner[record.group(1).upper()] = current
        if re.match(r"(WORKING-STORAGE|LINKAGE|PROCEDURE)\b", statement, re.I):
            current = ""
    body = " ".join(code for _, code in code_lines(text))
    for modes in re.findall(
        r"\bOPEN\s+((?:(?:INPUT|OUTPUT|I-O|EXTEND)\s+(?:[\w-]+\s*)+)+)", body, re.I
    ):
        mode = ""
        for word in modes.upper().split():
            if word in ("INPUT", "OUTPUT", "I-O", "EXTEND"):
                mode = word
            elif word in dd_of:
                files[dd_of[word]].reads |= mode in ("INPUT", "I-O")
                files[dd_of[word]].writes |= mode != "INPUT"
            else:
                break
    for name, record in re.findall(
        rf"\bREAD\s+({NAME})\s+(?:NEXT\s+)?(?:RECORD\s+)?INTO\s+({NAME})", body, re.I
    ):
        if name.upper() in dd_of:
            files[dd_of[name.upper()]].records.add(record.upper())
    for target, source in re.findall(rf"\b(?:RE)?WRITE\s+({NAME})\s+FROM\s+({NAME})", body, re.I):
        owner = record_owner.get(target.upper(), "")
        if owner in dd_of:
            files[dd_of[owner]].records.add(source.upper())
    return files


def _unique(links: list[Link]) -> list[Link]:
    seen: set[tuple[str, str]] = set()
    out = []
    for link in links:
        if (link.kind, link.target) not in seen:
            seen.add((link.kind, link.target))
            out.append(link)
    return out
