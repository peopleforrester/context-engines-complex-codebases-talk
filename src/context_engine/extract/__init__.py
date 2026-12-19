# ABOUTME: Turns a CardDemo checkout into typed nodes and edges, each citing its source line.
# ABOUTME: Deterministic: no model reads the code, so the same commit always gives the same graph.
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from context_engine.extract import jcl
from context_engine.extract.cobol import (
    FileUse,
    Program,
    embedded_jcl,
    field_moves,
    parse_program,
    record_boundaries,
)
from context_engine.extract.layout import Field, parse_layout
from context_engine.extract.model import Edge, Extraction, Key, Node

__all__ = ["Edge", "Extraction", "Key", "Node", "extract"]

UTILITY_PROGRAMS = {"SORT", "IDCAMS", "IEFBR14", "IEBGENER", "SDSF", "IEBCOPY", "FTP"}


class _Builder:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.nodes: dict[Key, Node] = {}
        self.edges: dict[tuple[Any, ...], Edge] = {}
        self.fields: dict[str, list[Field]] = {}
        self.unresolved: list[dict[str, Any]] = []

    def files(self, *suffixes: str) -> list[Path]:
        return sorted(
            p
            for folder in ("app", "samples")
            for p in (self.root / folder).rglob("*")
            if p.is_file() and p.suffix.lower() in suffixes
        )

    def node(self, kind: str, name: str, **props: Any) -> Key:
        key = Key(kind, name)
        node = self.nodes.setdefault(key, Node(key))
        node.props.update({k: v for k, v in props.items() if v not in (None, "")})
        return key

    def edge(self, src: Key, kind: str, dst: Key, path: Path, line: int, **props: Any) -> None:
        apart = ("start", "length", "step", "program", "schedule")
        identity = (src, kind, dst, *(props.get(name) for name in apart))
        if identity not in self.edges:
            self.edges[identity] = Edge(
                src, kind, dst, {"file": self.relative(path), "line": line, **props}
            )

    def relative(self, path: Path) -> str:
        return str(path.relative_to(self.root))


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def extract(root: Path) -> Extraction:
    """Extract the dependency graph and record layouts of a CardDemo checkout.

    Args:
        root: The checkout; everything under `app/` is read.

    Returns:
        Nodes, edges and the fields of every copybook record.
    """
    b = _Builder(root)
    copybooks = _copybooks(b)
    programs = _programs(b, copybooks)
    _moves(b, programs)
    cics = _cics(b)
    _steps(b, programs)
    _embedded_jobs(b, programs)
    _online_files(b, programs, cics)
    _tables(b)
    _schedule(b)
    _shape_by_length(b)
    for node in b.nodes.values():
        if node.key.kind == "Program" and "path" not in node.props:
            node.props["external"] = True
    return Extraction(list(b.nodes.values()), list(b.edges.values()), b.fields, b.unresolved)


def _copybooks(b: _Builder) -> dict[str, str]:
    texts: dict[str, str] = {}
    for path in b.files(".cpy", ".dcl"):
        name, text = path.stem.upper(), _read(path)
        texts[name] = text
        layout = parse_layout(text) if path.suffix.lower() == ".cpy" else []
        b.fields[name] = layout
        records = [f for f in layout if f.level == 1]
        b.node(
            "Copybook",
            name,
            path=b.relative(path),
            lines=len(text.splitlines()),
            records=[f.name for f in records],
            record_length=max((f.length for f in records), default=0),
        )
        for f in layout:
            if f.name != "FILLER" and Key("Field", f"{name}.{f.name}") not in b.nodes:
                key = b.node(
                    "Field",
                    f"{name}.{f.name}",
                    path=b.relative(path),
                    line=f.line,
                    start=f.start,
                    length=f.length,
                    record=f.record,
                    picture=f.picture,
                )
                b.edge(Key("Copybook", name), "HAS_FIELD", key, path, f.line)
    return texts


def _moves(b: _Builder, programs: dict[str, tuple[Path, Program]]) -> None:
    """Values moved between fields of two copybook records, when each name has one owner."""
    for path, program in programs.values():
        owners: dict[str, list[Key]] = {}
        for book in {link.target for link in program.links if link.kind == "COPIES"}:
            for f in b.fields.get(book, []):
                owners.setdefault(f.name, []).append(Key("Field", f"{book}.{f.name}"))
        for source, target, line in field_moves(_read(path)):
            src, dst = owners.get(source, []), owners.get(target, [])
            if len(set(src)) == 1 and len(set(dst)) == 1 and src[0] != dst[0]:
                b.edge(src[0], "MOVES_TO", dst[0], path, line, program=program.name)


def _programs(b: _Builder, copybooks: dict[str, str]) -> dict[str, tuple[Path, Program]]:
    out: dict[str, tuple[Path, Program]] = {}
    for path in b.files(".bms"):
        b.node(
            "Mapset", path.stem.upper(), path=b.relative(path), lines=len(_read(path).splitlines())
        )
    for path in b.files(".cbl"):
        text = _read(path)
        program = parse_program(path.stem.upper(), text, copybooks)
        out[program.name] = (path, program)
        b.node(
            "Program",
            program.name,
            path=b.relative(path),
            lines=len(text.splitlines()),
            online="EXEC CICS" in text.upper(),
        )
    targets = {
        "COPIES": "Copybook",
        "CALLS": "Program",
        "TRANSFERS_TO": "Program",
        "SHOWS": "Mapset",
        "QUERIES": "Table",
    }
    for path, program in out.values():
        for link in program.links:
            candidate = Key(targets[link.kind], link.target)
            if link.target == program.name or (link.via and candidate not in b.nodes):
                continue
            dst = b.node(*candidate)
            b.edge(Key("Program", program.name), link.kind, dst, path, link.line)
        linked = {
            (link.kind, link.via)
            for link in program.links
            if link.via and Key(targets[link.kind], link.target) in b.nodes
        }
        for item in program.dynamic:
            if (item.kind, item.argument) not in linked:
                b.unresolved.append(
                    {
                        "program": program.name,
                        "kind": item.kind,
                        "argument": item.argument,
                        "file": b.relative(path),
                        "line": item.line,
                    }
                )
    return out


def _cics(b: _Builder) -> dict[str, tuple[str, Path, int]]:
    files: dict[str, tuple[str, Path, int]] = {}
    for path in b.files(".csd", ".jcl"):
        text = _read(path)
        for match in re.finditer(
            r"DEFINE\s+(TRANSACTION|FILE)\s*\(\s*(\w+)\s*\)(.*?)(?=\bDEFINE\s|\Z)", text, re.S
        ):
            kind, name, body = match.group(1), match.group(2).upper(), match.group(3)
            line = text.count("\n", 0, match.start()) + 1
            if kind == "TRANSACTION":
                program = re.search(r"\bPROGRAM\s*\(\s*(\w+)", body)
                key = b.node("Transaction", name, path=b.relative(path))
                if program:
                    b.edge(key, "STARTS", b.node("Program", program.group(1).upper()), path, line)
            else:
                dsn = re.search(r"\bDSNAME\s*\(\s*([\w.]+)", body)
                if dsn:
                    files[name] = (dsn.group(1).upper(), path, line)
    return files


def _steps(b: _Builder, programs: dict[str, tuple[Path, Program]]) -> None:
    members = {p.stem.upper(): _read(p) for p in b.files(".ctl")}
    procedures = {p.stem.upper(): jcl.parse(_read(p)) for p in b.files(".prc")}
    for path in b.files(".jcl", ".prc"):
        is_proc = path.suffix.lower() == ".prc"
        owner = b.node(
            "Procedure" if is_proc else "Job",
            path.stem.upper(),
            path=b.relative(path),
            lines=len(_read(path).splitlines()),
        )
        counts: dict[str, int] = {}
        for step in jcl.expand(jcl.parse(_read(path)), procedures):
            counts[step.name] = counts.get(step.name, 0) + 1
            suffix = f"#{counts[step.name]}" if counts[step.name] > 1 else ""
            label = f"{owner.name}{'(proc)' if is_proc else ''}.{step.name}{suffix}"
            key = b.node("Step", label, path=b.relative(path), line=step.line, program=step.program)
            b.edge(owner, "HAS_STEP", key, path, step.line)
            _step_effects(b, key, step, path, programs, members)


def _step_effects(
    b: _Builder,
    key: Key,
    step: jcl.Step,
    path: Path,
    programs: dict[str, tuple[Path, Program]],
    members: dict[str, str],
) -> None:
    program = jcl.hosted_program(step)
    if program and program not in UTILITY_PROGRAMS:
        b.edge(key, "RUNS", b.node("Program", program), path, step.line)
        _bind_files(b, key, step, path, program, programs)

    for cluster in jcl.clusters(step.control("SYSIN")):
        dataset = b.node(
            "Dataset",
            cluster.name,
            path=b.relative(path),
            line=cluster.line,
            record_length=cluster.record_length or None,
            key_length=cluster.key_length or None,
            key_offset=cluster.key_offset,
        )
        b.edge(key, "DEFINES", dataset, path, cluster.line)
        target = dataset
        if cluster.base:
            target = b.node("Dataset", cluster.base)
            b.edge(dataset, "INDEXES", target, path, cluster.line)
        if cluster.key_length:
            b.edge(
                key,
                "HARDCODES",
                target,
                path,
                cluster.key_line,
                start=cluster.key_offset + 1,
                length=cluster.key_length,
                text=cluster.key_text,
                label="VSAM key",
            )

    for source, target_name in jcl.copies(step, lambda name: members.get(name, "")):
        src, dst = b.node("Dataset", source), b.node("Dataset", target_name)
        line = step.line
        b.edge(key, "READS", src, path, line)
        b.edge(key, "WRITES", dst, path, line)
        b.edge(src, "COPIED_TO", dst, path, line, step=key.name, reshaped=jcl.rewrites_record(step))
    sortin = step.dd("SORTIN")
    for offset in jcl.sort_offsets(step):
        for name in sortin.datasets if sortin else []:
            b.edge(
                key,
                "HARDCODES",
                b.node("Dataset", name),
                path,
                offset.line,
                start=offset.start,
                length=offset.length,
                text=offset.text,
                label=offset.label,
            )


def _bind_files(
    b: _Builder,
    key: Key,
    step: jcl.Step,
    path: Path,
    program: str,
    programs: dict[str, tuple[Path, Program]],
) -> None:
    """Join a step's DD names to the files opened by its program and whatever that calls."""
    pending, seen = [program], set()
    while pending:
        name = pending.pop()
        if name in seen or name not in programs:
            continue
        seen.add(name)
        source, parsed = programs[name]
        pending += [link.target for link in parsed.links if link.kind == "CALLS"]
        for use in parsed.batch_files.values():
            dd = step.dd(use.name)
            boundaries = record_boundaries(_read(source)).get(use.name, [])
            for dsn in dd.datasets if dd else []:
                dataset = b.node("Dataset", dsn)
                for start, length, line, text in boundaries:
                    b.edge(
                        Key("Program", name),
                        "HARDCODES",
                        dataset,
                        source,
                        line,
                        start=start,
                        length=length,
                        text=text,
                        label="record declared in the program",
                    )
                _use(b, Key("Program", name), use, dataset, source)
                if use.reads:
                    b.edge(key, "READS", dataset, path, dd.line if dd else step.line)
                if use.writes:
                    b.edge(key, "WRITES", dataset, path, dd.line if dd else step.line)


def _embedded_jobs(b: _Builder, programs: dict[str, tuple[Path, Program]]) -> None:
    """Programs that write JCL to the internal reader, with any byte positions they override."""
    procedures = {p.stem.upper(): jcl.parse(_read(p)) for p in b.files(".prc")}
    for path, program in programs.values():
        cards = embedded_jcl(_read(path))
        if not cards:
            continue
        source = [number for number, _ in cards]
        own = {text.strip() for _, text in cards}
        steps = jcl.parse("\n".join(text for _, text in cards))
        key = Key("Program", program.name)
        for step in steps:
            if step.proc in procedures:
                b.edge(key, "SUBMITS", b.node("Procedure", step.proc), path, source[step.line - 1])
        for step in jcl.expand(steps, procedures):
            sortin = step.dd("SORTIN")
            for offset in jcl.sort_offsets(step):
                for name in sortin.datasets if sortin and offset.text in own else []:
                    b.edge(
                        key,
                        "HARDCODES",
                        b.node("Dataset", name),
                        path,
                        source[offset.line - 1],
                        start=offset.start,
                        length=offset.length,
                        text=offset.text,
                        label=offset.label,
                    )


def _use(b: _Builder, program: Key, use: FileUse, dataset: Key, source: Path) -> None:
    if use.reads:
        b.edge(program, "READS", dataset, source, use.line, via=use.name)
    if use.writes:
        b.edge(program, "WRITES", dataset, source, use.line, via=use.name)
    for book, node in list(b.nodes.items()):
        if book.kind == "Copybook" and use.records & set(node.props.get("records", [])):
            b.edge(dataset, "SHAPED_BY", book, source, use.line, basis="read or written through it")


def _online_files(
    b: _Builder, programs: dict[str, tuple[Path, Program]], cics: dict[str, tuple[str, Path, int]]
) -> None:
    for path, program in programs.values():
        for use in program.cics_files.values():
            if use.name in cics:
                _use(
                    b, Key("Program", program.name), use, b.node("Dataset", cics[use.name][0]), path
                )


def _tables(b: _Builder) -> None:
    for path in b.files(".ddl"):
        text = _read(path)
        for match in re.finditer(r"CREATE\s+TABLE\s+([\w.]+)", text, re.I):
            b.node(
                "Table",
                match.group(1).upper().split(".")[-1],
                path=b.relative(path),
                line=text.count("\n", 0, match.start()) + 1,
            )


def _schedule(b: _Builder) -> None:
    """Job order from Control-M conditions; the same job may appear in several schedules.

    A condition is named <schedule>-<job>, so each link records the schedule of both ends. A
    chain is real only where the end of one link and the start of the next share a schedule.
    """
    for path in b.files(".controlm"):
        text = _read(path)
        for folder in ET.fromstring(text):
            schedule = folder.attrib.get("FOLDER_NAME", "")
            for job in folder.iter("JOB"):
                name = job.attrib["JOBNAME"].upper()
                for condition in job.findall("INCOND"):
                    before, _, job_before = condition.attrib["NAME"].rpartition("-")
                    at = text.find(f'<INCOND NAME="{condition.attrib["NAME"]}"')
                    b.edge(
                        b.node("Job", name),
                        "RUNS_AFTER",
                        b.node("Job", job_before.upper()),
                        path,
                        text.count("\n", 0, at) + 1,
                        schedule=schedule,
                        after_schedule=before,
                    )


def _shape_by_length(b: _Builder) -> None:
    """Tie a dataset to a copybook by record length when a program reads one and copies the other.

    CBSTM03A receives its records from a called subroutine, so no READ names the copybook. The
    dataset's defined length and the copybook's length agree, and the edge says that is the basis.
    """
    shaped = {e.src for e in b.edges.values() if e.type == "SHAPED_BY"}
    calls: dict[Key, set[Key]] = {}
    for e in list(b.edges.values()):
        if e.type == "CALLS":
            calls.setdefault(e.dst, set()).add(e.src)
    for e in list(b.edges.values()):
        if e.type not in ("READS", "WRITES") or e.src.kind != "Program" or e.dst in shaped:
            continue
        length = b.nodes[e.dst].props.get("record_length")
        readers = {e.src} | calls.get(e.src, set())
        for c in list(b.edges.values()):
            if (
                length
                and c.type == "COPIES"
                and c.src in readers
                and b.nodes[c.dst].props.get("record_length") == length
            ):
                b.edge(
                    e.dst,
                    "SHAPED_BY",
                    c.dst,
                    b.root / c.props["file"],
                    c.props["line"],
                    basis="same record length in the same program",
                )
