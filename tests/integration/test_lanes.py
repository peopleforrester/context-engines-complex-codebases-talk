# ABOUTME: The lane plan for the demo change: every dependent file has exactly one owner.
# ABOUTME: A sort and the layout it builds share a lane, since neither can be right alone.
import pytest

from context_engine.demo import fresh_copy
from context_engine.engine import Engine
from context_engine.facts import Fact
from context_engine.grader import grade
from context_engine.lanes import Lane, changed_files, lane_briefing, plan, withheld
from context_engine.workingcopy import WorkingCopy

pytestmark = pytest.mark.integration


def test_every_graded_file_has_exactly_one_owner(loaded: None, carddemo: object) -> None:
    with Engine() as engine:
        lanes = plan(engine, "CVTRA05Y", 253, "TRAN-MERCHANT-ZIP")
    owned = [f for lane in lanes for f in lane.files]
    assert len(owned) == len(set(owned))
    assert {c.file for c in grade(carddemo).dependents} <= set(owned)  # type: ignore[arg-type]
    assert "app/cpy/CVTRA05Y.cpy" in owned
    sort = next(lane for lane in lanes if "app/jcl/CREASTMT.JCL" in lane.files)
    assert "app/cpy/COSTM01.CPY" in sort.files


def test_a_lane_is_briefed_from_its_own_copy_about_its_own_files(loaded: None) -> None:
    with Engine() as engine:
        lanes = plan(engine, "CVTRA05Y", 253, "TRAN-MERCHANT-ZIP")
        lane = next(x for x in lanes if x.name == "TRANIDX.jcl")
        with WorkingCopy("test-lane", list(lane.artifacts)) as copy:
            copy.pull(engine.graph)
            text = lane_briefing(copy, lane, "CVTRA05Y", 253)
    assert "TRANIDX.jcl:27" in text and "CREASTMT" not in text


def test_facts_from_an_agent_that_changed_nothing_are_withheld() -> None:
    """A live agent once reported an edit it had not made, and the fact reached the center."""
    lane = Lane("TRANFILE.jcl", ("Step:TRANFILE.STEP20",), ("app/jcl/TRANFILE.jcl",))
    claim = Fact("Step:TRANFILE.STEP20", "change_status", "KEYS was changed from 304 to 309",
                 "app/jcl/TRANFILE.jcl", 84)  # fmt: skip
    with fresh_copy("test") as folder:
        assert changed_files(lane, folder) == []
        assert [r.check for r in withheld([claim], [])] == ["edit"]
        path = folder / lane.files[0]
        path.write_text(path.read_text().replace("KEYS(26 304)", "KEYS(26 309)"))
        assert changed_files(lane, folder) == list(lane.files)
        assert withheld([claim], changed_files(lane, folder)) == []
