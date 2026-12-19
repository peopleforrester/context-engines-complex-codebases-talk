Phase: 3.3 Promote
Approved: 2026-12-19T02:26:19Z by Michael (sha256:11b27f89c692)

<!-- ABOUTME: Where this repository's work stands; overwritten as phases complete. -->
<!-- ABOUTME: How it got here is in decisions.md. -->

# Project state

## Current Plan

Build everything the talk abstract commits to (issue #2). Only public or synthetic code and
data enters this repository.

- [x] Research notes imported, private references removed
- [x] Extractors and ontology: COBOL, copybook layouts, JCL, CICS, Db2, scheduler
- [x] Stores and queries: Neo4j graph; Postgres tables, full-text and vectors
- [x] Router and briefing engine
- [x] Hooks, fact checks and per-agent working copies
- [x] Measurement: five question types, each store alone against the engine; ontology ablation
- [x] Demo: one change with and without the engine, graded independently of the graph
- [x] Docs, checklist, CI

## Open

- [ ] Dry run of the stage demo by 2027-03-09
- [ ] Rerun `context-engine demo` on the models current in March 2027
- [ ] A routing rule for questions that go through a program's files ("which jobs read the files that
      CBTRN02C writes?"), scored on questions written after the rule
