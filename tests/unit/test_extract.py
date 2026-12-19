# ABOUTME: Extraction over real CardDemo sources, checked against facts read by hand in the code.
# ABOUTME: Each expected edge names the artifact where a reader can confirm it.
import re
from pathlib import Path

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


def test_no_file_holding_a_shifted_position_is_missed(
    carddemo: Path, extraction: Extraction
) -> None:
    """Compare the graph with a plain text sweep for the positions the demo change moves.

    LISTCAT.txt is a printed catalog listing and CSLKPCDY holds telephone area codes.
    """
    unrelated = {"LISTCAT.txt", "CSLKPCDY.cpy"}
    position = re.compile(r"\b(263|304|305)\b")
    swept = {
        (str(path.relative_to(carddemo)), number)
        for folder in ("app", "samples")
        for path in (carddemo / folder).rglob("*")
        if path.is_file() and path.name not in unrelated and "data" not in path.parts[-3:]
        for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1)
        if position.search(line[:72])
    }
    known = {(e.props["file"], e.props["line"]) for e in extraction.edges if e.type == "HARDCODES"}
    # CBTRN03C writes the 304 as the length of the filler before the timestamp it declares next.
    known = {(f, n - 1) if f.endswith("CBTRN03C.cbl") else (f, n) for f, n in known}
    assert len(swept) >= 12
    assert swept <= known, sorted(swept - known)


def test_a_program_that_submits_inline_jcl_is_tied_to_the_procedure(
    extraction: Extraction,
) -> None:
    assert ("CORPT00C", "TRANREPT") in edges(extraction, "SUBMITS")


def test_moves_between_record_fields_are_followed(extraction: Extraction) -> None:
    moves = edges(extraction, "MOVES_TO")
    zip_field = "CVTRA05Y.TRAN-MERCHANT-ZIP"
    assert (zip_field, "CVEXPORT.EXP-TRAN-MERCHANT-ZIP") in moves
    assert (zip_field, "COTRN02.MZIPI") in moves
    assert ("CVTRA06Y.DALYTRAN-MERCHANT-ZIP", zip_field) in moves


def test_transactions_defined_inside_a_job_are_counted(extraction: Extraction) -> None:
    names = {n.key.name for n in extraction.nodes if n.key.kind == "Transaction"}
    assert len(names) == 30 and "CCDM" in names


def test_schedule_links_carry_the_calendar_they_belong_to(extraction: Extraction) -> None:
    links = {
        (e.src.name, e.dst.name, e.props["schedule"], e.props["after_schedule"])
        for e in extraction.edges
        if e.type == "RUNS_AFTER"
    }
    daily, refresh = "DAILY-TransactionBackup", "WEEKLY-DisclosureGroupsRefresh"
    assert ("TRANBKP", "CLOSEFIL", daily, daily) in links
    assert {s for a, b, s, _ in links if (a, b) == ("OPENFIL", "WAITSTEP")} == {
        daily,
        refresh,
        "MONTHLY-InterestCalculation",
    }
    assert ("CLOSEFIL", "MNTTRDB2", refresh, "WEEKLY-TransactionTypesDBRefresh") in links
