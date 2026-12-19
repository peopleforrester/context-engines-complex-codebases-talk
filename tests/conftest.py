# ABOUTME: Shared fixtures: the pinned CardDemo checkout and its extraction, built once per run.
# ABOUTME: Tests that need CardDemo fetch it through the same code path a reader uses.
from pathlib import Path

import pytest

from context_engine.corpus import ensure_corpus
from context_engine.extract import Extraction, extract
from context_engine.ontology import load_ontology, with_fields
from context_engine.stores.graph import GraphStore
from context_engine.stores.tables import TableStore


@pytest.fixture(scope="session")
def carddemo() -> Path:
    return ensure_corpus()


@pytest.fixture(scope="session")
def extraction(carddemo: Path) -> Extraction:
    return extract(carddemo)


@pytest.fixture(scope="session")
def loaded(carddemo: Path, extraction: Extraction) -> None:
    """Both stores hold CardDemo. Needs `docker compose up -d --wait`."""
    full = with_fields(extraction)
    load_ontology().validate(full)
    with GraphStore() as graph:
        graph.load(full)
    with TableStore() as tables:
        tables.load(full, carddemo)
