# ABOUTME: Reads fixed-format COBOL: keeps columns 8 to 72, drops comments, joins statements.
# ABOUTME: Line numbers survive so every extracted fact can cite the line it came from.
from __future__ import annotations

import re
from collections.abc import Iterator

LITERAL = re.compile(r"'[^']*'|\"[^\"]*\"")


def code_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield (line number, code) for each non-comment line, columns 8 to 72."""
    for number, raw in enumerate(text.splitlines(), 1):
        if len(raw) > 6 and raw[6] in "*/":
            continue
        code = raw[7:72].rstrip()
        if code.strip():
            yield number, code


def statements(text: str) -> Iterator[tuple[int, str]]:
    """Yield (first line number, text) for each period-terminated statement.

    A period ends a statement only outside a literal and before a space or line end, so
    `PIC 9.99` and `VALUE 'Thank you. '` stay whole.
    """
    start, parts = 0, ""
    for number, code in code_lines(text):
        if not parts:
            start = number
        parts += " " + code.strip()
        while (end := _period(parts)) is not None:
            yield start, parts[:end].strip()
            parts = parts[end + 1 :]
            start = number
            if not parts.strip():
                parts = ""
    if parts.strip():
        yield start, parts.strip()


def _period(text: str) -> int | None:
    masked = LITERAL.sub(lambda m: "_" * len(m.group()), text)
    found = re.search(r"\.(?=\s|$)", masked)
    return found.start() if found else None
