# ABOUTME: Guards what a public repository must never carry: machine paths, private notes, secrets.
# ABOUTME: Also checks that every relative link in the documentation resolves.
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TEXT_SUFFIXES = {".md", ".py", ".yaml", ".yml", ".toml", ".sql", ".cypher", ".json", ".txt", ""}
PRIVATE = {
    "a path on someone's machine": re.compile(r"/home/[a-z]|/Users/[A-Za-z]|~/repos/"),
    "a confidential-note reference": re.compile(r"confidential", re.I),
    "an API key": re.compile(r"sk-ant-[A-Za-z0-9]|ghp_[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}"),
    "an email address": re.compile(r"[\w.]+@(?:gmail|neo4j|performantpro)\.com"),
}
LINK = re.compile(r"\]\((?!https?://|#|mailto:)([^)#\s]+)")


def tracked() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [ROOT / line for line in out.splitlines() if (ROOT / line).is_file()]


@pytest.mark.parametrize("what", PRIVATE)
def test_no_private_material(what: str) -> None:
    found = [
        f"{path.relative_to(ROOT)}:{n}"
        for path in tracked()
        if path.suffix in TEXT_SUFFIXES and path != Path(__file__).resolve()
        for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1)
        if PRIVATE[what].search(line)
    ]
    assert not found, f"{what} in {found}"


def test_relative_links_resolve() -> None:
    broken = [
        f"{path.relative_to(ROOT)} -> {target}"
        for path in tracked()
        if path.suffix == ".md"
        for target in LINK.findall(path.read_text())
        if not (path.parent / target).exists()
    ]
    assert not broken, broken


def test_no_listed_private_term_appears() -> None:
    """Terms that must stay out are listed in an untracked file, since a public list names them."""
    listed = ROOT / ".private-terms"
    if not listed.exists():
        pytest.skip("no .private-terms file in this checkout")
    terms = [t.strip() for t in listed.read_text().splitlines() if t.strip()]
    pattern = re.compile(r"\b(" + "|".join(map(re.escape, terms)) + r")\b", re.I)
    found = [
        f"{path.relative_to(ROOT)}:{n}"
        for path in tracked()
        if path.suffix in TEXT_SUFFIXES and path != listed
        for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1)
        if pattern.search(line)
    ]
    assert not found, found
