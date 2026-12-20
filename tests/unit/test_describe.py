# ABOUTME: Descriptions of artifacts, taken from comments, document tables and CICS definitions.
# ABOUTME: A request that says "the posting job" is matched against these.
from pathlib import Path

from context_engine.extract import Extraction
from context_engine.extract.describe import describe


def test_descriptions_carry_the_words_a_developer_would_use(
    extraction: Extraction, carddemo: Path
) -> None:
    said = describe(extraction, carddemo)
    assert "Post the records from daily transaction file" in said["Program:CBTRN02C"]
    assert "Disclosure Group" in said["Job:DISCGRP"]
    assert "Account Data" in said["Dataset:AWS.M2.CARDDEMO.ACCTDATA.VSAM.KSDS"]


def test_descriptions_leave_out_the_license_and_the_code(
    extraction: Extraction, carddemo: Path
) -> None:
    text = "\n".join(describe(extraction, carddemo).values()).lower()
    assert "apache" not in text and "copyright" not in text and " pic " not in text
