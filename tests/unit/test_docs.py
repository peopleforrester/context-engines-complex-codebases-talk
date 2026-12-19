# ABOUTME: The published pages against the files they describe: tables, links, commands, rules.
# ABOUTME: A number that no longer matches results/ or a link to a missing file fails here.
import re

import pytest
import yaml

from context_engine.corpus import ROOT
from context_engine.report import PAGE, fill_page

PAGES = [p for p in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")] if p.is_file()]


def test_the_measurement_tables_match_the_results() -> None:
    assert fill_page(PAGE.read_text()) == PAGE.read_text(), "run: context-engine report"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: str(p.relative_to(ROOT)))
def test_every_local_link_resolves(page: object) -> None:
    missing = [
        target
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", page.read_text())  # type: ignore[attr-defined]
        if "://" not in target
        and not target.startswith("mailto:")
        and not (page.parent / target).exists()  # type: ignore[attr-defined]
    ]
    assert not missing, missing


def test_the_routing_page_covers_every_rule_and_query() -> None:
    page = (ROOT / "docs" / "routing.md").read_text()
    for rule in yaml.safe_load((ROOT / "config" / "routing.yaml").read_text())["rules"]:
        assert f"`{rule['name']}`" in page, rule["name"]
    queries = (ROOT / "docs" / "queries.md").read_text()
    for path in (ROOT / "queries").rglob("*.*"):
        assert f"`{path.stem}`" in queries, path.name


def test_the_ontology_page_covers_every_kind_and_relation() -> None:
    page = (ROOT / "docs" / "schema.md").read_text()
    ontology = yaml.safe_load((ROOT / "config" / "ontology.yaml").read_text())
    for name in [*ontology["kinds"], *ontology["relations"], *ontology["attributes"]]:
        assert f"`{name}`" in page, name
