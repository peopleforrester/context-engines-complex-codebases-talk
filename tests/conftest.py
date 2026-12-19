# ABOUTME: Shared fixtures: the pinned CardDemo checkout and its extraction, built once per run.
# ABOUTME: Tests that need CardDemo fetch it through the same code path a reader uses.
from pathlib import Path

import pytest

from context_engine.corpus import ensure_corpus
from context_engine.extract import Extraction, extract


@pytest.fixture(scope="session")
def carddemo() -> Path:
    return ensure_corpus()


@pytest.fixture(scope="session")
def extraction(carddemo: Path) -> Extraction:
    return extract(carddemo)
