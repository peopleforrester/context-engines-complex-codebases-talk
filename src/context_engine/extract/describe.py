# ABOUTME: Collects what comments and documents say about each artifact in plain words.
# ABOUTME: A request such as "the account master" is matched against these, not against names.
from __future__ import annotations

import re
from pathlib import Path

from context_engine.extract.model import Extraction

DESCRIBED = ("Program", "Job", "Procedure", "Dataset", "Copybook", "Transaction", "Mapset", "Table")
PREFIX = "AWS.M2.CARDDEMO."
# Lines every file repeats: license, version stamps and banners.
BOILERPLATE = re.compile(
    r"copyright|all rights reserved|licen[sc]e|apache|required by applicable|as is|warranties|"
    r"either express|language governing|you may|ver: carddemo|application *:|^type *:|"
    r"^program *:|software distributed|http|\bpic\b|\bvalue\b|^copy |working storage|^step \d",
    re.I,
)
HEADER_LINES = 60


def _comments(path: Path) -> list[str]:
    """Comment text near the top of a source file, without banners and the license."""
    out = []
    for row in path.read_text(encoding="utf-8", errors="replace").splitlines()[:HEADER_LINES]:
        if row.startswith("//*"):
            text = row[3:72]
        elif len(row) > 7 and row[6] == "*":
            text = row[7:72]
        else:
            continue
        text = re.sub(r"^function *:", "", text.strip(" *-=+"), flags=re.I).strip()
        if re.search(r"[a-z]{3}", text, re.I) and not BOILERPLATE.search(text):
            out.append(text)
    return out


def _document_rows(root: Path, names: dict[str, list[str]]) -> dict[str, list[str]]:
    """Table rows in the documents: the words beside each artifact's name."""
    found: dict[str, list[str]] = {}
    documents = [root / "README.md", *sorted((root / "app").rglob("*.md"))]
    for path in documents:
        for row in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if not row.lstrip().startswith("|"):
                continue
            cells = [c.strip(" `*") for c in row.strip().strip("|").split("|")]
            words = [c for c in cells if " " in c and c.upper() not in names]
            for cell in cells:
                for identity in names.get(cell.upper(), []):
                    found.setdefault(identity, []).extend(words)
    return found


def _csd_descriptions(root: Path, names: dict[str, list[str]]) -> dict[str, list[str]]:
    """DESCRIPTION texts of the CICS definitions."""
    found: dict[str, list[str]] = {}
    for path in sorted((root / "app").rglob("*")):
        if path.suffix.lower() != ".csd":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for definition in re.split(r"\bDEFINE\b", text)[1:]:
            name = re.match(r"\s*\w+\(([^)]+)\)", definition)
            words = re.search(r"DESCRIPTION\(([^)]+)\)", definition)
            if name and words:
                for identity in names.get(name.group(1).strip().upper(), []):
                    found.setdefault(identity, []).append(words.group(1).strip().lower())
    return found


def describe(extraction: Extraction, root: Path) -> dict[str, str]:
    """One description per artifact that the codebase says anything about.

    Args:
        extraction: The graph, for the names and the files behind them.
        root: The CardDemo checkout.

    Returns:
        Node id to text: the name, then each distinct thing said about it.
    """
    names: dict[str, list[str]] = {}
    paths: dict[str, str] = {}
    titles: dict[str, str] = {}
    families: dict[str, list[str]] = {}
    for node in extraction.nodes:
        if node.key.kind not in DESCRIBED:
            continue
        identity = f"{node.key.kind}:{node.key.name}"
        titles[identity] = f"{node.key.kind.lower()} {node.key.name.removeprefix(PREFIX)}"
        names.setdefault(node.key.name.upper(), []).append(identity)
        if node.props.get("path"):
            paths[identity] = node.props["path"]
        if node.key.kind == "Dataset" and node.key.name.startswith(PREFIX):
            stem = node.key.name.removeprefix(PREFIX).split(".")[0]
            families.setdefault(stem, []).append(identity)
    said = _document_rows(root, names)
    for identity, words in _csd_descriptions(root, names).items():
        said.setdefault(identity, []).extend(words)
    for identity, path in paths.items():
        if (root / path).is_file():
            said.setdefault(identity, []).extend(_comments(root / path))
    # The flat file, the cluster and the backup of one file share its description.
    for members in families.values():
        shared = [w for m in members for w in said.get(m, [])]
        for member in members:
            said[member] = list(shared)
    return {
        identity: f"{titles[identity]}: " + ". ".join(dict.fromkeys(words))
        for identity, words in sorted(said.items())
        if words
    }
