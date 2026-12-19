Phase: 2.2 Implement
Approved: 2026-12-19T02:26:19Z by Michael (sha256:11b27f89c692)

<!-- ABOUTME: Where this repository's work stands; overwritten as phases complete. -->
<!-- ABOUTME: How it got here is in decisions.md. -->

# Project state

## Current Plan

Build everything the talk abstract commits to (issue #2). Only public or synthetic code and
data enters this repository.

- [ ] Research notes imported, private references removed
- [ ] Extractors and ontology: COBOL, copybook layouts, JCL, CICS, Db2, scheduler
- [ ] Stores and queries: Neo4j graph; Postgres tables, full-text and vectors
- [ ] Router and briefing engine
- [ ] Hooks, fact checks and per-agent working copies
- [ ] Measurement: five question types, each store alone against the engine; ontology ablation
- [ ] Demo: one change with and without the engine, graded independently of the graph
- [ ] Docs, checklist, CI
