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
- [x] Router that resolves descriptions, scored on 40 new questions (engine 0.51, text search 0.47)
- [x] Unseen change with 11 dependents, 50 runs: Haiku 8 with the engine, plain Opus 11

## Open

- [ ] Dry run of the stage demo by 2027-03-09
- [ ] Rerun `context-engine demo` on the models current in March 2027
- [ ] Decide how the talk words its central claim. Supported: a briefing helps small models on short
      requests. Not supported: Opus misses the dependency, or Haiku with the engine equals Opus.
- [ ] Teach the extractors the kinds of dependent the unseen change showed: rows typed in a job, records
      declared again in a program, screen fields. Needs another unseen change to test it.
- [ ] Send questions about a single fact to text search. Needs a third question set.
