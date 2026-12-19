<!-- ABOUTME: Append-only record of approvals, choices and rejected approaches. -->
<!-- ABOUTME: A wrong entry is corrected by a later one, never edited. -->

# Decisions

## 2026-12-19T02:26:19Z · 1.3 · Plan approved

Michael: build everything the abstract commits to, complete enough for reviewers, with the
research brought over first. Plan sha256:11b27f89c692, issue #2.

## 2026-12-19T02:26:19Z · 1.2 · Demo codebase: AWS CardDemo, pinned

Public COBOL, Apache-2.0, with JCL, VSAM, CICS, Db2, IMS and MQ. Its dependencies cross
languages: sort steps and index definitions hardcode byte offsets of a record whose copybook
they never name. Fetched at a pinned commit by the tooling, not vendored.

## 2026-12-19T02:26:19Z · 1.2 · Rejected approaches

### REJECTED: Relate CLI `pull` and `push` for the working copies
**Why:** the Python package ships the library without the CLI, and `pull` refuses `:memory:`.
**Status:** Revisit when the package ships the CLI.
**Do not suggest:** asking readers to install a second binary for one step.

### REJECTED: A separate search engine beside Postgres
**Why:** CardDemo is small; a JVM search service adds setup without changing what the
measurement shows. Postgres full-text search is the search path, and the docs say so.
**Status:** Revisit when the corpus outgrows one Postgres.
**Do not suggest:** claiming the results describe Elasticsearch or OpenSearch.
