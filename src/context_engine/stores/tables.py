# ABOUTME: The Postgres side: artifact and edge tables, exact and full-text search, vectors.
# ABOUTME: Runs named SQL files; embeddings come from a small model that runs on the CPU.
from __future__ import annotations

import hashlib
import os
import time
from collections.abc import Iterator
from functools import cached_property
from pathlib import Path
from types import TracebackType
from typing import TYPE_CHECKING, Any

import numpy
import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from context_engine.config import query, settings
from context_engine.corpus import ROOT
from context_engine.extract.describe import describe
from context_engine.extract.model import Extraction
from context_engine.stores.graph import node_id

if TYPE_CHECKING:
    from fastembed import TextEmbedding

MODEL = "BAAI/bge-small-en-v1.5"
CHUNK_LINES = 25
TEXT_FILES = {
    ".cbl",
    ".cpy",
    ".jcl",
    ".prc",
    ".bms",
    ".csd",
    ".ddl",
    ".dcl",
    ".ctl",
    ".md",
    ".controlm",
    ".ca7",
    ".dbd",
    ".psb",
}


def _vector(values: Any) -> str:
    return "[" + ",".join(f"{v:.7f}" for v in values) + "]"


def chunks(root: Path) -> Iterator[tuple[str, int, int, str]]:
    """Cut every source and document file into 25-line passages: (file, first, last, text)."""
    files = [
        root / "README.md",
        *sorted((root / "app").rglob("*")),
        *sorted((root / "samples").rglob("*")),
    ]
    for path in files:
        if not path.is_file() or path.suffix.lower() not in TEXT_FILES:
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").replace("\x00", " ").splitlines()
        for start in range(0, len(lines), CHUNK_LINES):
            body = "\n".join(row.rstrip() for row in lines[start : start + CHUNK_LINES])
            if body.strip():
                name = str(path.relative_to(root))
                yield name, start + 1, min(start + CHUNK_LINES, len(lines)), body


class TableStore:
    """One connection to Postgres."""

    def __init__(self) -> None:
        self.connection = psycopg.connect(
            settings().postgres, autocommit=True, row_factory=dict_row
        )

    def __enter__(self) -> TableStore:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.connection.close()

    @cached_property
    def embedder(self) -> TextEmbedding:
        # Imported here because it takes longer to load than most briefings take to build.
        from fastembed import TextEmbedding

        folder = os.environ.get("FASTEMBED_CACHE_PATH", str(Path.home() / ".cache" / "fastembed"))
        return TextEmbedding(MODEL, cache_dir=folder)

    def run(self, name: str, **params: Any) -> list[dict[str, Any]]:
        """Run `queries/sql/<name>.sql`."""
        text = query("sql", name)
        return list(self.connection.execute(text, params))

    def search_meaning(self, text: str, limit: int) -> list[dict[str, Any]]:
        vector = _vector(next(iter(self.embedder.query_embed(text))))
        return self.run("search_meaning", embedding=vector, limit=limit)

    def resolve(self, text: str, limit: int) -> list[dict[str, Any]]:
        """Artifacts whose descriptions are closest to the text."""
        vector = _vector(next(iter(self.embedder.query_embed(text))))
        return self.run("resolve", embedding=vector, limit=limit)

    def search_inside(self, text: str, ids: list[str], limit: int) -> list[dict[str, Any]]:
        """Passages closest to the text, from the files of the given artifacts only."""
        vector = _vector(next(iter(self.embedder.query_embed(text))))
        return self.run("search_inside", embedding=vector, ids=ids, limit=limit)

    def _embeddings(self, texts: list[str]) -> list[str]:
        """Embed the passages, reusing the saved vectors when the same texts were embedded before.

        The repository ships the vectors for the pinned commit under vectors/, as half-precision
        floats. Changing the texts or the model computes them again, which takes minutes of CPU.
        """
        digest = hashlib.sha256("\x00".join([MODEL, *texts]).encode()).hexdigest()[:16]
        saved = ROOT / "vectors" / f"{digest}.npy"
        if not saved.exists():
            rows, started = [], time.monotonic()
            for i, vector in enumerate(self.embedder.embed(texts, batch_size=32), 1):
                rows.append(vector)
                if i % 100 == 0 or i == len(texts):
                    left = (time.monotonic() - started) / i * (len(texts) - i)
                    print(
                        f"\r  embedding passages {i}/{len(texts)} "
                        f"({100 * i // len(texts)}%), about {left:.0f} s left ",
                        end="" if i < len(texts) else "\n",
                        flush=True,
                    )
            saved.parent.mkdir(parents=True, exist_ok=True)
            numpy.save(saved, numpy.asarray(rows, dtype=numpy.float16))
        return [_vector(v) for v in numpy.load(saved)]

    def load(self, extraction: Extraction, root: Path) -> dict[str, int]:
        """Rebuild every table from the extraction and the files themselves."""
        cut = list(chunks(root))
        vectors = self._embeddings([c[3] for c in cut])
        described = describe(extraction, root)
        described_vectors = self._embeddings(list(described.values()))
        with self.connection.transaction(), self.connection.cursor() as cur:
            cur.execute(query("sql", "schema"))
            cur.executemany(
                "INSERT INTO artifact VALUES (%s, %s, %s, %s, %s, %s)",
                [
                    (
                        node_id(n.key),
                        n.key.kind,
                        n.key.name,
                        n.props.get("path"),
                        n.props.get("lines"),
                        Jsonb(n.props),
                    )
                    for n in extraction.nodes
                ],
            )
            cur.executemany(
                "INSERT INTO edge VALUES (%s, %s, %s, %s, %s, %s, %s)",
                [
                    (
                        i,
                        node_id(e.src),
                        e.type,
                        node_id(e.dst),
                        e.props["file"],
                        e.props["line"],
                        Jsonb(e.props),
                    )
                    for i, e in enumerate(extraction.edges)
                ],
            )
            cur.executemany(
                "INSERT INTO field VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                [
                    (book, f.record, f.name, f.level, f.start, f.length, f.picture, f.line)
                    for book, fields in extraction.fields.items()
                    for f in fields
                ],
            )
            cur.executemany(
                "INSERT INTO source_line VALUES (%s, %s, %s)",
                [
                    (file, first + i, row)
                    for file, first, _, body in cut
                    for i, row in enumerate(body.split("\n"))
                ],
            )
            cur.executemany(
                "INSERT INTO chunk (id, file, first_line, last_line, text, embedding) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                [(i, *c, v) for i, (c, v) in enumerate(zip(cut, vectors, strict=True))],
            )
            cur.execute(
                "INSERT INTO term SELECT u.lexeme, c.id, cardinality(u.positions) "
                "FROM chunk c CROSS JOIN LATERAL unnest(c.words) AS u"
            )
            cur.executemany(
                "INSERT INTO description VALUES (%s, %s, %s)",
                [
                    (identity, text, vector)
                    for (identity, text), vector in zip(
                        described.items(), described_vectors, strict=True
                    )
                ],
            )
        return {
            "artifacts": len(extraction.nodes),
            "edges": len(extraction.edges),
            "passages": len(cut),
        }
