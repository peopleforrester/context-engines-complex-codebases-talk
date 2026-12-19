# ABOUTME: The ontology admits what CardDemo holds, and refuses or filters what it does not define.
# ABOUTME: The narrow file drops the relations that carry a layout change into jobs.
from pathlib import Path

import pytest

from context_engine.extract import Edge, Extraction, Key, Node
from context_engine.ontology import NARROW, OntologyError, load_ontology, with_fields


def test_the_full_ontology_admits_everything_extracted(extraction: Extraction) -> None:
    load_ontology().validate(with_fields(extraction))


def test_an_edge_between_the_wrong_kinds_is_refused() -> None:
    job, book = Key("Job", "J"), Key("Copybook", "C")
    bad = Extraction([Node(job), Node(book)], [Edge(job, "COPIES", book)], {})
    with pytest.raises(OntologyError, match="COPIES cannot start at a Job"):
        load_ontology().validate(bad)


def test_the_narrow_ontology_keeps_code_and_loses_data(extraction: Extraction) -> None:
    kept = load_ontology(NARROW).restrict(extraction)
    assert {e.type for e in kept.edges} == {"COPIES", "CALLS"}
    assert {n.key.kind for n in kept.nodes} == {"Program", "Copybook"}


def test_undefined_kinds_in_the_file_are_refused(tmp_path: Path) -> None:
    broken = tmp_path / "o.yaml"
    broken.write_text(
        "kinds: {A: {}}\nattributes: {}\nrelations: {R: {from: [A], to: [B], meaning: m}}\n"
    )
    with pytest.raises(OntologyError, match="undefined kinds"):
        load_ontology(broken)
