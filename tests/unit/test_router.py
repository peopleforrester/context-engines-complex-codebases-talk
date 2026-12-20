# ABOUTME: Routing decisions over the real CardDemo names: entities found, rules fired, follow-ups.
# ABOUTME: Runs without a database; the lexicon comes straight from the extraction.
import pytest

from context_engine.extract import Extraction
from context_engine.ontology import load_ontology
from context_engine.router import Router
from context_engine.stores.graph import node_id

TRANSACT = "Dataset:AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS"


@pytest.fixture(scope="module")
def router(extraction: Extraction) -> Router:
    names = [(node_id(n.key), n.key.kind, n.key.name) for n in extraction.nodes]
    return Router(names, load_ontology())


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Widen TRAN-MERCHANT-ZIP in CVTRA05Y", "Field:CVTRA05Y.TRAN-MERCHANT-ZIP"),
        ("open app/cpy/CVTRA05Y.cpy", "Copybook:CVTRA05Y"),
        ("who writes AWS.M2.CARDDEMO.TRANSACT.VSAM.KSDS?", TRANSACT),
        ("who writes TRANSACT.VSAM.KSDS?", TRANSACT),
        ("who writes the TRANSACT file?", TRANSACT),
        ("what does transaction code CAUP start?", "Transaction:CAUP"),
        ("make the merchant zip on a transaction longer", "Field:CVTRA05Y.TRAN-MERCHANT-ZIP"),
    ],
)
def test_finds_the_artifact_a_request_names(router: Router, text: str, expected: str) -> None:
    assert expected in [e.id for e in router.route(text).entities]


def test_a_kind_word_next_to_a_name_settles_which_one(router: Router) -> None:
    assert [e.id for e in router.route("what runs after the job TRANREPT?").entities] == [
        "Job:TRANREPT"
    ]


@pytest.mark.parametrize(
    ("text", "rules"),
    [
        ("What breaks if I widen TRAN-MERCHANT-ZIP in CVTRA05Y?", ["layout_change"]),
        ("Which programs depend on CSUTLDTC?", ["program_change", "inside"]),
        ("Who writes the TRANSACT file?", ["dataset_use"]),
        ("How is CVTRA05Y connected to the job CREASTMT?", ["chain"]),
        ("What is scheduled before job TRANBKP?", ["job_order", "inside"]),
        ("How many programs are there?", ["count"]),
        ("Which copybook is included by the most programs?", ["rank"]),
        ("Which copybooks are unused?", ["unused"]),
        ("Where does 'FIELDS=(263,16' appear?", ["literal"]),
        ("Where is WS-REJECT-COUNT set?", ["literal"]),
        ("How is interest worked out for an account?", ["meaning"]),
        ("Tell me about CBSTM03A", ["about"]),
        ("Which jobs read the files that CBTRN02C writes?", ["file_flow", "inside"]),
        ("What consumes the output of the job INTCALC?", ["file_flow", "inside"]),
        ("Thanks, that looks good", []),
    ],
)
def test_sends_each_kind_of_request_to_its_rule(
    router: Router, text: str, rules: list[str]
) -> None:
    assert [r.name for r in router.route(text).rules] == rules


def test_a_follow_up_borrows_the_subject_from_earlier_messages(router: Router) -> None:
    earlier = [
        "I could widen TRAN-MERCHANT-ZIP in CVTRA05Y to 15 characters. Shall I?",
        "The build is green.",
    ]
    route = router.route("yes, do that", earlier)
    assert route.entities[0].id == "Field:CVTRA05Y.TRAN-MERCHANT-ZIP"
    assert [r.name for r in route.rules] == ["layout_change"]


def test_a_full_request_ignores_earlier_subjects(router: Router) -> None:
    route = router.route("How many jobs are there?", ["Widen TRAN-MERCHANT-ZIP in CVTRA05Y"])
    assert not route.entities
