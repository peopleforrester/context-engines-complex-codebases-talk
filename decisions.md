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

## 2026-12-19T03:57:00Z · 2.3 · The plain arm is not a straw man

A first trial asked plain agents to make every other change the repository needs, and both fixed all ten
dependents then known, plus one the graph lacked. The demo therefore runs two wordings on three models,
and the docs report the cells where the engine changed nothing.

## 2026-12-19T03:57:00Z · 2.3 · Facts need an edit behind them

A sub-agent reported an edit it had not made, and the stored fact was false. Lanes now withhold every
fact from an agent whose files are unchanged.

## 2026-12-19T03:57:00Z · 2.3 · Embeddings are committed

The vectors for the pinned commit are in `vectors/` (1.7 MB, half precision), so a reader's first load
takes seconds. Changing the texts or the model recomputes them.

## 2026-12-19T03:57:00Z · 2.3 · Rejected approaches

### REJECTED: Scoring the thorough request by files named in the final message
**Why:** an agent named two index jobs to say they needed no change, and the score counted them.
**Status:** Permanent for requests that ask for fixes.
**Do not suggest:** a model as judge of the message; the patch already answers the question.

## 2026-12-20T00:15:45Z · 1.2 · Three tests, fixed before any of them runs

Opus fixed or named all 11 dependents without the engine, so the central claim needs a harder case.
The tasks, graders, run counts and readings below are committed before the first run. Every run that
finishes is kept and reported.

1. **Does an instruction turn warnings into fixes?** The briefing for a layout change now says the byte
   positions are part of the change. Short request, Haiku and Sonnet, five runs each, against the
   recorded runs that got the facts alone. The instruction stays if more runs fix all 11 on both models.
2. **Does Opus miss dependents when four record changes arrive together?** Tasks `release` and
   `releasethorough`, 18 dependents, five runs per model and arm, on Haiku, Sonnet and Opus. The claim
   "a strong model misses dependents on its own" holds for a wording if at least two of Opus's five plain
   runs leave a dependent unfixed (thorough), or unfixed and unnamed (short). If not, the talk says that
   Opus does not need the engine on this codebase.
3. **Does the new file rule work on questions nobody tuned for?** 38 questions written from the source by
   a writer with no access to the engine, scored after the rule was committed. The first score is the
   reported one, whatever is fixed later.
