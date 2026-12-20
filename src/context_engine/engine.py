# ABOUTME: Runs before a turn: routes the request, queries the stores, writes a short briefing.
# ABOUTME: Every line of a briefing states a fact and cites the file and line behind it.
from __future__ import annotations

import re
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from types import TracebackType
from typing import Any

from context_engine.ontology import Ontology, load_ontology
from context_engine.router import DATASET_PREFIX, Entity, Route, Router, Rule
from context_engine.stores.graph import GraphStore
from context_engine.stores.tables import TableStore

CHARACTERS_PER_TOKEN = 1.5
DESCRIPTION_CHARACTERS = 160
# A capitalized word inside a sentence: "which Kafka topic".
PROPER_NOUN = re.compile(r"(?<=[a-z,] )[A-Z][A-Za-z]{2,}\b")
ALL_STORES = frozenset({"graph", "sql", "search", "vector"})
Row = dict[str, Any]


def estimate_tokens(text: str) -> int:
    """Estimated tokens. Three live briefings held 1.3 to 1.8 characters a token; English 3.3."""
    return round(len(text) / CHARACTERS_PER_TOKEN)


@dataclass
class Section:
    """A heading and its lines, most important first."""

    title: str
    lines: list[str]


@dataclass
class Briefing:
    text: str
    route: Route
    stores: list[str] = field(default_factory=list)
    milliseconds: float = 0.0

    @property
    def tokens(self) -> int:
        return estimate_tokens(self.text)


def short(name: str) -> str:
    return name.removeprefix(DATASET_PREFIX)


class Engine:
    """The context engine.

    Args:
        ontology: What the stores hold and what words mean; the full ontology by default.
        allowed: Stores that may answer. The measurement uses this to test one at a time.
        chains: Where chain queries run, `graph` or `sql`. Both versions return the same rows.
    """

    def __init__(
        self,
        ontology: Ontology | None = None,
        allowed: Iterable[str] = ALL_STORES,
        chains: str = "graph",
    ) -> None:
        self.ontology = ontology or load_ontology()
        self.allowed = frozenset(allowed)
        self.chains = chains
        self.graph = GraphStore()
        self.tables = TableStore()
        names = [
            (r["id"], r["kind"], r["name"])
            for r in self.tables.run("lexicon")
            if r["kind"] in self.ontology.kinds
        ]
        self.router = Router(names, self.ontology)

    def __enter__(self) -> Engine:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.graph.driver.close()
        self.tables.connection.close()

    def chain(self, name: str, **params: Any) -> list[Row]:
        """Run a chain query on whichever store this engine uses for chains."""
        store = self.graph if self.chains == "graph" else self.tables
        return store.run(name, **params)

    def aggregate(self, name: str, **params: Any) -> list[Row]:
        """Run a count or ranking on SQL, or on the graph when only the graph may answer."""
        store = self.tables if "sql" in self.allowed else self.graph
        return store.run(name, **params)

    def brief(
        self,
        prompt: str,
        recent: Iterable[str] = (),
        budget_tokens: int | None = None,
        advice: bool = True,
    ) -> Briefing:
        """Write the briefing for a prompt; the text is empty when no rule applies.

        Args:
            prompt: The request.
            recent: Earlier messages, oldest first, for a follow-up that names nothing.
            budget_tokens: Replaces the budget in config/routing.yaml.
            advice: Also print what a rule says to do with its facts.
        """
        started = time.perf_counter()
        route = self.router.route(prompt, recent)
        if not route.entities and self._names_a_stranger(route.text):
            return Briefing("", route, [], (time.perf_counter() - started) * 1000)
        sections: list[Section] = []
        stores: list[str] = []
        if not route.entities and "vector" in self.allowed:
            route, sections = self._describe(route)
            stores += ["vector"] if sections else []
        for rule in route.rules:
            store = self.chains if rule.store == "graph" else rule.store
            if store == "sql" and self.allowed == {"graph"}:
                store = "graph"
            if store not in self.allowed:
                continue
            found = [s for name in rule.queries for s in self._answer(name, rule, route) if s.lines]
            if found:
                sections += found
                stores += [store] if store not in stores else []
        if route.entities and {"graph", "sql"} & self.allowed:
            sections += self._recorded(route.entities)
        told = [r.advice for r in route.rules if r.advice] if advice else []
        text = self._render(route, sections, told, budget_tokens or self._budget(route))
        return Briefing(text, route, stores, (time.perf_counter() - started) * 1000)

    def _names_a_stranger(self, text: str) -> bool:
        """True when the request names a product or system the repository never mentions."""
        words = PROPER_NOUN.findall(text)
        return bool(words) and bool(self.tables.run("unknown_words", words=words))

    def _describe(self, route: Route) -> tuple[Route, list[Section]]:
        """Stand-ins for a request that describes artifacts and names none."""
        if any(rule.name not in ("meaning", "file_flow") for rule in route.rules):
            return route, []
        wanted = self.router.describe
        rows = self.tables.resolve(route.text, wanted["limit"])
        close = [r for r in rows if r["score"] >= wanted["minimum_score"]]
        if not close:
            return route, []
        found = [Entity(r["id"], r["kind"], r["name"], "") for r in close]
        lines = [f"- {r['text'][:DESCRIPTION_CHARACTERS]}" for r in close]
        resolved = self.router.route_resolved(route, found)
        resolved.rules += [r for r in route.rules if r.name == "meaning"]
        title = "The request names no artifact. Closest by description, best first:"
        return resolved, [Section(title, lines)]

    def _budget(self, route: Route) -> int:
        """The token budget: larger when one request changes several record layouts."""
        changing = any(rule.name == "layout_change" for rule in route.rules)
        books = {book for book, _, _ in self._changes(route)} if changing else set()
        extra = max(len(books) - 1, 0) * self.router.budget_tokens_per_extra_change
        return self.router.budget_tokens + extra

    def _answer(self, name: str, rule: Rule, route: Route) -> list[Section]:
        answers: dict[str, Callable[[Rule, Route], list[Section]]] = {
            "layout_impact": self._layout_impact,
            "reshaped_layouts": self._reshaped_layouts,
            "field_moves": self._field_moves,
            "copybook_users": self._copybook_users,
            "file_flow": self._file_flow,
            "program_impact": self._program_impact,
            "path_between": self._path_between,
            "job_order": self._job_order,
            "dataset_use": self._dataset_use,
            "count_by_kind": self._count,
            "rank": self._rank,
            "unused": self._unused,
            "search_literal": self._literal,
            "about": self._about,
            "search_meaning": self._meaning,
            "search_inside": self._inside,
        }
        return answers[name](rule, route)

    def _render(self, route: Route, sections: list[Section], advice: list[str], budget: int) -> str:
        """Fill the budget from the top; whole lines only, with a count of what was left out."""
        if not sections:
            return ""
        subject = ", ".join(f"{e.kind.lower()} {short(e.name)}" for e in route.entities[:4])
        out = [
            "Dependency facts for this request"
            + (f" ({subject})" if subject else "")
            + ", read from the repository just now:",
            *advice,
        ]
        reserve = 60

        def fits(rows: list[str]) -> bool:
            text = "\n".join(rows)
            return (
                estimate_tokens(text) <= budget - reserve / CHARACTERS_PER_TOKEN
                and len(text) <= self.router.budget_characters - reserve
            )

        hidden = 0
        for section in sections:
            kept = 0
            for line in section.lines:
                addition = [line] if kept else [section.title, line]
                if hidden or not fits([*out, *addition]):
                    hidden += 1
                    continue
                out += addition
                kept += 1
        if hidden:
            out.append(f"({hidden} more not shown; the budget is spent.)")
        return "\n".join(out) if len(out) > 1 + len(advice) else ""

    # Layout changes

    def _changes(self, route: Route) -> list[tuple[str, int, Entity]]:
        """(copybook, first changing byte, entity) for each field or copybook in the request."""
        out: list[tuple[str, int, Entity]] = []
        for entity in route.entities:
            if entity.kind == "Field":
                book, _, _ = entity.name.partition(".")
                start = self.chain("about", id=entity.id)[0]["start"]
                out.append((book, start, entity))
            elif entity.kind == "Copybook" and entity.name not in {b for b, _, _ in out}:
                out.append((entity.name, 1, entity))
        return out

    def _field_at(self, copybook: str, row: Row) -> str:
        fields = self.tables.run(
            "fields_at", copybook=copybook, start=row["start"], length=row["length"]
        )
        exact = [f["name"] for f in fields if f["start"] == row["start"]]
        return str((exact or [f["name"] for f in fields] or [""])[0])

    def _layout_impact(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for book, start, _ in self._changes(route):
            includes = {r["file"] for r in self.chain("copybook_users", copybook=book)}
            silent: list[str] = []
            included: list[str] = []
            for row in self.chain("layout_impact", copybook=book, from_byte=start):
                end = row["start"] + row["length"] - 1
                name = self._field_at(book, row)
                line = (
                    f"- {row['file']}:{row['line']} `{row['text']}` uses bytes {row['start']}-{end}"
                    + (f", today {name}" if name else "")
                )
                if row["file"] in includes:
                    included.append(line)
                    continue
                via = [book, row["program"], *map(short, row["datasets"]), row["holder"]]
                chain = " > ".join(filter(None, via))
                silent.append(f"{line}. Level {row['level']}: {chain}")
            what = f"Byte positions written as numbers, from byte {start} of {book} on"
            out.append(Section(f"{what}, in files that never name {book}:", silent))
            out.append(Section(f"{what}, in programs that include it:", included))
        return out

    def _reshaped_layouts(self, rule: Rule, route: Route) -> list[Section]:
        lines = []
        for book, _, _ in self._changes(route):
            for row in self.chain("reshaped_layouts", copybook=book):
                lines.append(
                    f"- {row['copybook']} (included by {row['program']}, "
                    f"{row['file']}:{row['line']}) lays out {short(row['dataset'])}, "
                    f"which {row['step']} builds from {book} records"
                )
        return [Section("Second layouts that must keep matching a sort's output:", lines)]

    def _field_moves(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for book, _, entity in self._changes(route):
            if entity.kind != "Field":
                continue
            lines = [
                f"- {r['target']}, {r['length']} bytes ({r['program']}, {r['file']}:{r['line']})"
                for r in self.chain("field_moves", copybook=book, field=entity.name)
            ]
            name = entity.name.split(".")[-1]
            out.append(Section(f"Fields {name} is moved into; a shorter one cuts it off:", lines))
        return out

    def _copybook_users(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for book in dict.fromkeys(b for b, _, _ in self._changes(route)):
            rows = self.chain("copybook_users", copybook=book)
            lines = [f"- {r['program']} ({r['file']}:{r['line']})" for r in rows]
            out.append(Section(f"Programs that include {book} and need recompiling:", lines))
        return out

    # Other chains

    def _file_flow(self, rule: Rule, route: Route) -> list[Section]:
        """One line per file the subject touches, with everyone on the other side of it."""
        out = []
        for entity in (e for e in route.entities if e.kind in ("Program", "Job")):
            files: dict[tuple[str, str], dict[str, list[str]]] = {}
            for r in self.chain("file_flow", subject=entity.id):
                line = f"- {self._meaning_of(r['use'])} {short(r['dataset'])}"
                others = files.setdefault((line, f"({r['file']}:{r['line']})"), {})
                if r["other"]:
                    who = f"{r['other_kind'].lower()} {r['other']}"
                    others.setdefault(self._meaning_of(r["other_use"]), []).append(who)
            lines = [
                line
                + "".join(f"; {use} it too: {', '.join(who)}" for use, who in others.items())
                + f" {cited}"
                for (line, cited), others in files.items()
            ]
            out.append(Section(f"Files of {entity.name}, and who else uses each one:", lines))
        return out

    def _program_impact(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for entity in (e for e in route.entities if e.kind == "Program"):
            rows = self.chain("program_impact", program=entity.name)
            lines = [
                f"- Level {r['level']}: {r['kind'].lower()} {r['name']} "
                f"{self._meaning_of(r['relation'])} {r['next']} ({r['file']}:{r['line']})"
                for r in rows
            ]
            out.append(Section(f"What reaches {entity.name}, nearest first:", lines))
        return out

    def _meaning_of(self, relation: str) -> str:
        known = self.ontology.relations.get(relation)
        return known.meaning if known else relation

    def _path_between(self, rule: Rule, route: Route) -> list[Section]:
        source, target = route.entities[0], route.entities[-1]
        rows = self.chain("path_between", source=source.id, target=target.id)
        lines = []
        for row in rows:
            names = [short(node.split(":", 1)[1]) for node in row["chain"]]
            for left, why, right in zip(names, row["evidence"], names[1:], strict=False):
                lines.append(f"- {left} - {why} - {right}")
        return [
            Section(f"Shortest chain from {short(source.name)} to {short(target.name)}:", lines)
        ]

    def _job_order(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for entity in (e for e in route.entities if e.kind == "Job"):
            rows = self.chain("job_order", job=entity.name)
            rows.sort(key=lambda r: (r["side"] == "after", r["level"], r["job"]))
            lines = [f"- {r['level']} {r['side']}: {r['job']} ({r['schedule']})" for r in rows]
            out.append(Section(f"Jobs scheduled around {entity.name}, in links:", lines))
        return out

    def _dataset_use(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for entity in (e for e in route.entities if e.kind == "Dataset"):
            lines = []
            for r in self.chain("dataset_use", dataset=entity.name):
                verb = self._meaning_of(r["relation"])
                ends = (short(r["name"]), "it") if r["incoming"] else ("it", short(r["name"]))
                lines.append(f"- {ends[0]} {verb} {ends[1]} ({r['file']}:{r['line']})")
            # Programs and steps that read or write come before definitions and copies.
            lines = list(dict.fromkeys(lines))
            lines.sort(key=lambda s: 0 if " writes it" in s else 1 if " reads it" in s else 2)
            out.append(Section(f"Use of {short(entity.name)}:", lines))
        return out

    def _about(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for entity in route.entities[:4]:
            for row in self.chain("about", id=entity.id):
                title = f"{row['kind']} {short(row['name'])}"
                where = f" ({row['file']}:{row['line']})" if row["file"] else ""
                size = f", {row['lines']} lines" if row["lines"] else ""
                span = (
                    f", bytes {row['start']}-{row['start'] + row['length'] - 1}, "
                    f"{row['picture'] or 'group'}"
                    if row["start"]
                    else ""
                )
                groups: dict[str, list[str]] = {}
                for link in row["links"]:
                    meaning = self._meaning_of(link["relation"])
                    name = short(link["name"])
                    label = (
                        meaning if link["outgoing"] else f"{link['kind'].lower()} that {meaning} it"
                    )
                    groups.setdefault(label, []).append(name)
                lines = [
                    f"- {label}: {', '.join(sorted(set(names)))}"
                    for label, names in sorted(groups.items())
                ]
                out.append(Section(f"{title}{where}{size}{span}:", lines or ["- no links found"]))
        return out

    # Tables

    def _count(self, rule: Rule, route: Route) -> list[Section]:
        lines = []
        for kind in route.kinds[:1]:
            row = self.aggregate("count_by_kind", kind=kind)[0]
            size = f", {row['lines']} lines" if row["lines"] else ""
            lines.append(f"- {row['total']} {kind.lower()} artifacts in the repository{size}")
        return [Section("Counted from the tables:", lines)]

    def _rank(self, rule: Rule, route: Route) -> list[Section]:
        """Rank by size, or by the relation joining the two kinds the request mentions."""
        if not route.kinds:
            return []
        kind = route.kinds[0]
        relation = self._relation_into(kind, route.kinds[1:])
        if relation:
            rows = self.aggregate("rank_by_links", relation=relation, kind=kind, limit=5)
            title = f"{kind} artifacts by number of incoming '{self._meaning_of(relation)}' links:"
        else:
            rows = self.aggregate("rank_by_size", kind=kind, limit=5)
            title = f"{kind} artifacts ranked by lines of source:"
        return [Section(title, [f"- {short(r['name'])}: {r['total']}" for r in rows])]

    def _unused(self, rule: Rule, route: Route) -> list[Section]:
        if not route.kinds:
            return []
        kind = route.kinds[0]
        relation = self._relation_into(kind, route.kinds[1:] or ["Program"])
        if not relation:
            return []
        rows = self.aggregate("unused", kind=kind, relation=relation)
        title = f"{kind} artifacts that no {self._meaning_of(relation)} link reaches:"
        return [Section(title, [f"- {r['name']} ({r['file']})" for r in rows])]

    def _relation_into(self, kind: str, sources: list[str]) -> str:
        """The relation from one of `sources` into `kind`, as the ontology defines it."""
        for source in sources:
            for relation in self.ontology.relations.values():
                if kind in relation.targets and source in relation.sources and source != kind:
                    return relation.name
        return ""

    # Search

    def _literal(self, rule: Rule, route: Route) -> list[Section]:
        out = []
        for literal in route.literals[:3]:
            rows = self.tables.run("search_literal", literal=literal, limit=25)
            lines = [f"- {r['file']}:{r['line']} `{r['text'].strip()}`" for r in rows]
            out.append(Section(f"Lines containing `{literal}`:", lines))
        return out

    def _meaning(self, rule: Rule, route: Route) -> list[Section]:
        rows = self.tables.search_meaning(route.text, 12)
        if not rows or rows[0]["score"] < rule.minimum_score:
            return []
        return [Section("Passages closest in meaning:", passages(rows))]

    def _inside(self, rule: Rule, route: Route) -> list[Section]:
        ids = [e.id for e in route.entities]
        rows = self.tables.search_inside(route.text, ids, 5)
        names = ", ".join(short(e.name) for e in route.entities[:4])
        return [Section(f"Passages of {names} closest to the request:", passages(rows))]

    def _recorded(self, entities: list[Entity]) -> list[Section]:
        """Current facts earlier turns recorded on the artifacts in the request."""
        rows = self.graph.run("facts_about", ids=[e.id for e in entities])
        lines = [
            f"- {short(r['subject'])} {r['attribute'].replace('_', ' ')}: {r['value']} "
            f"({r['file']}:{r['line']})"
            for r in rows
        ]
        return [Section("Recorded by earlier turns and checked against the source:", lines)]


def passages(rows: list[Row]) -> list[str]:
    """Search results as briefing lines, each with its file and line range."""
    return [f"- {r['file']}:{r['line']}-{r['last_line']}\n{squeeze(r['text'])}" for r in rows]


def squeeze(text: str) -> str:
    """Drop blank and banner lines and runs of spaces, which spend tokens and say nothing."""
    rows = (" ".join(row.split()) for row in text.splitlines())
    return "\n".join(row for row in rows if row.strip("*-/ +=0123456789"))
