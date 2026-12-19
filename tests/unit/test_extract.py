# ABOUTME: Extraction over real CardDemo sources, checked against facts read by hand in the code.
# ABOUTME: Each expected edge names the artifact where a reader can confirm it.
import pytest

from context_engine.extract import Extraction

TRANSACT = "AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS"


def edges(ex: Extraction, kind: str) -> set[tuple[str, str]]:
    return {(e.src.name, e.dst.name) for e in ex.edges if e.type == kind}


@pytest.mark.parametrize(
    ("kind", "src", "dst"),
    [
        ("COPIES", "CBTRN02C", "CVTRA05Y"),
        ("COPIES", "CBSTM03A", "COSTM01"),
        ("CALLS", "CBSTM03A", "CBSTM03B"),
        ("CALLS", "CORPT00C", "CSUTLDTC"),
        ("TRANSFERS_TO", "COSGN00C", "COADM01C"),
        ("TRANSFERS_TO", "COMEN01C", "COTRN00C"),
        ("STARTS", "CAUP", "COACTUPC"),
        ("READS", "CBTRN03C", "AWS.M2.CARDDEMO.TRANSACT.DALY"),
        ("WRITES", "CBTRN02C", TRANSACT),
        ("WRITES", "COTRN02C", TRANSACT),
        ("READS", "COTRN00C", TRANSACT),
        ("READS", "CBSTM03B", "AWS.M2.CARDDEMO.TRXFL.VSAM.KSDS"),
        ("SHAPED_BY", TRANSACT, "CVTRA05Y"),
        ("SHAPED_BY", "AWS.M2.CARDDEMO.TRXFL.VSAM.KSDS", "COSTM01"),
        ("COPIED_TO", TRANSACT, "AWS.M2.CARDDEMO.TRANSACT.BKUP"),
        ("COPIED_TO", TRANSACT, "AWS.M2.CARDDEMO.TRXFL.SEQ"),
        ("COPIED_TO", "AWS.M2.CARDDEMO.TRXFL.SEQ", "AWS.M2.CARDDEMO.TRXFL.VSAM.KSDS"),
        ("INDEXES", "AWS.M2.CARDDEMO.TRANSACT.VSAM.AIX", TRANSACT),
        ("RUNS_AFTER", "TRANBKP", "CLOSEFIL"),
    ],
)
def test_edges_read_by_hand(extraction: Extraction, kind: str, src: str, dst: str) -> None:
    assert (src, dst) in edges(extraction, kind)


def test_hardcoded_offsets_into_the_transaction_record(extraction: Extraction) -> None:
    found = {
        (
            e.props["file"].rsplit("/", 1)[-1],
            e.dst.name.rsplit("CARDDEMO.", 1)[-1],
            e.props["start"],
            e.props["length"],
        )
        for e in extraction.edges
        if e.type == "HARDCODES"
    }
    assert {
        ("CREASTMT.JCL", "TRANSACT.VSAM.KSDS", 263, 16),
        ("TRANREPT.jcl", "TRANSACT.BKUP", 263, 16),
        ("TRANREPT.jcl", "TRANSACT.BKUP", 305, 10),
        ("TRANREPT.prc", "TRANSACT.BKUP", 263, 16),
        ("TRANFILE.jcl", "TRANSACT.VSAM.KSDS", 305, 26),
        ("TRANIDX.jcl", "TRANSACT.VSAM.KSDS", 305, 26),
    } <= found


def test_a_procedure_override_binds_the_callers_dataset(extraction: Extraction) -> None:
    assert ("TRANREPT.STEP05R.PRC001", TRANSACT) in edges(extraction, "READS")


def test_every_edge_has_both_ends_and_a_source_line(extraction: Extraction) -> None:
    known = {n.key for n in extraction.nodes}
    for e in extraction.edges:
        assert e.src in known and e.dst in known, e
        assert e.props["file"] and e.props["line"] >= 1, e


def test_called_programs_missing_from_the_repository_are_marked(extraction: Extraction) -> None:
    external = {n.key.name for n in extraction.nodes if n.props.get("external")}
    assert "CEE3ABD" in external and "CBSTM03B" not in external


def test_names_reached_through_variables_are_real_artifacts(extraction: Extraction) -> None:
    present = {n.key for n in extraction.nodes if "path" in n.props}
    for e in extraction.edges:
        if e.type in ("TRANSFERS_TO", "SHOWS"):
            assert e.dst in present, e


def test_unresolvable_dynamic_names_are_reported_not_guessed(extraction: Extraction) -> None:
    assert all({"program", "argument", "line"} <= set(row) for row in extraction.unresolved)
