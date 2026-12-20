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
- [x] Rule for questions about files, scored on 38 held-out questions (engine 0.33, text search 0.36)
- [x] Instruction to fix dependents; harder task with four changes and 18 dependents on three models

## Open

- [ ] Dry run of the stage demo by 2027-03-09
- [ ] Rerun `context-engine demo` on the models current in March 2027
- [ ] Resolve a description ("the account master") to an artifact before routing: 19 of 32 answerable
      held-out questions name none. Score it on a new set by another writer; the first set is used up.
- [ ] Test briefing version 3 on a record change nobody has tuned for
- [ ] Decide how the talk words its central claim: Opus finds nearly every dependent without the engine
