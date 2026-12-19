# ABOUTME: Computes the byte position and length of every field in a COBOL record description.
# ABOUTME: Handles display, packed and binary usage, OCCURS and REDEFINES; positions start at 1.
from __future__ import annotations

import re
from dataclasses import dataclass, field

from context_engine.extract.source import statements

ENTRY = re.compile(r"^(\d{2})\s+(.*)$", re.S)
PICTURE = re.compile(r"\bPIC(?:TURE)?\s+(?:IS\s+)?(\S+)", re.I)
OCCURS = re.compile(r"\bOCCURS\s+(?:\d+\s+TO\s+)?(\d+)", re.I)
REDEFINES = re.compile(r"\bREDEFINES\s+([\w-]+)", re.I)
KEYWORDS = {"PIC", "PICTURE", "REDEFINES", "OCCURS", "VALUE", "VALUES", "USAGE", "COMP", "COMP-3"}


@dataclass(frozen=True)
class Field:
    """One data item: its level, position within its 01 record, and where it is declared."""

    record: str
    name: str
    level: int
    start: int
    length: int
    picture: str
    line: int


@dataclass
class _Item:
    level: int
    name: str
    line: int
    picture: str
    size: int
    occurs: int
    redefines: str
    children: list[_Item] = field(default_factory=list)

    def unit(self) -> int:
        """Bytes in one occurrence."""
        if not self.children:
            return self.size
        return sum(c.total() for c in self.children if not c.redefines)

    def total(self) -> int:
        return self.unit() * self.occurs


def picture_size(picture: str, usage: str) -> int:
    """Bytes a PICTURE occupies under a usage clause."""
    expanded = re.sub(r"(.)\((\d+)\)", lambda m: m.group(1) * int(m.group(2)), picture.upper())
    digits = expanded.count("9")
    usage = usage.upper()
    if re.search(r"\b(COMP-3|COMPUTATIONAL-3|PACKED-DECIMAL)\b", usage):
        return digits // 2 + 1
    if re.search(r"\b(COMP|COMP-4|COMP-5|BINARY|COMPUTATIONAL)\b", usage):
        return 2 if digits <= 4 else 4 if digits <= 9 else 8
    size = sum(1 for ch in expanded if ch not in "SVP")
    return size + (1 if "SEPARATE" in usage else 0)


def _items(text: str) -> list[_Item]:
    roots: list[_Item] = []
    stack: list[_Item] = []
    for line, statement in statements(text):
        match = ENTRY.match(statement)
        if not match:
            continue
        level, rest = int(match.group(1)), match.group(2)
        if level in (66, 88) or not (1 <= level <= 49 or level == 77):
            continue
        # A VALUE literal may contain words that look like clauses.
        clauses = re.split(r"\bVALUES?\b", rest, maxsplit=1, flags=re.I)[0]
        first = clauses.split()[0].upper() if clauses.split() else "FILLER"
        name = "FILLER" if first in KEYWORDS else first
        picture = PICTURE.search(clauses)
        pic = picture.group(1) if picture else ""
        usage = clauses[picture.end() :] if picture else clauses
        occurs = OCCURS.search(clauses)
        redefines = REDEFINES.search(clauses)
        item = _Item(
            level,
            name,
            line,
            pic,
            picture_size(pic, usage) if pic else 0,
            int(occurs.group(1)) if occurs else 1,
            redefines.group(1).upper() if redefines else "",
        )
        while stack and stack[-1].level >= level:
            stack.pop()
        (stack[-1].children if stack else roots).append(item)
        stack.append(item)
    return roots


def parse_layout(text: str) -> list[Field]:
    """Every field in the text with its byte position; OCCURS items give the first occurrence."""
    out: list[Field] = []

    def place(item: _Item, start: int, record: str) -> None:
        out.append(
            Field(record, item.name, item.level, start, item.total(), item.picture, item.line)
        )
        position = start
        starts: dict[str, int] = {}
        for child in item.children:
            at = starts.get(child.redefines, position) if child.redefines else position
            starts[child.name] = at
            place(child, at, record)
            if not child.redefines:
                position += child.total()

    for root in _items(text):
        place(root, 1, root.name)
    return out
