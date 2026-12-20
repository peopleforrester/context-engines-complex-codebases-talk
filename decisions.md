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

## 2026-12-20T01:22:14Z · 2.3 · What the three tests showed

1. The instruction stays. Runs that fixed all 11 on the short request went from 0 to 3 of 5 on Haiku and
   from 1 to 4 of 5 on Sonnet.
2. Opus does not need the engine here. One of its five short release runs left a dependent unfixed and
   unnamed, and none of the thorough ones did; the claim needed two.
3. The engine scored 0.33 on the held-out questions, against 0.80 on the author's own. Most held-out
   questions describe an artifact without naming it, and the rules need a name.

The release briefing had hit its fixed budget and dropped two facts. Nearly every dependent missed on the
short wording with the engine was one of those two. The budget now grows with the number of layouts a
request changes. The affected Haiku and Sonnet cells are rerun; the first runs stay in the table as
"first version".

## 2026-12-20T01:56:20Z · 2.3 · Version 3 of the instruction

With the larger budget (version 2), all 15 short release runs left the export field too short, Opus's
five included; without the engine Opus left it once in five. The instruction named only byte positions.
Version 3 names second layouts and short receiving fields too, and tells the agent to keep searching. It
is rerun on the short release, five runs per model. This is tuning on a known task, and the docs say so.

## 2026-12-20T02:14:31Z · 2.3 · Version 3 is the engine's current briefing

On the short release all 15 version 3 runs fixed all 18 dependents: Haiku at a median of $0.06, Sonnet at
$0.45, Opus at $2.36. Plain Opus did so in four of five, at $1.75. The held-out questions have been seen,
so a later router needs a new set.

## 2026-12-20T11:54:35Z · 2.1 · A router that works from descriptions, and its test fixed in advance

The first held-out set showed that 19 of 32 answerable questions name no artifact. The router now matches
such a request against comments and documents, and adds passages from a named file. It was tuned on the
author's 40 questions and on that first set, which is therefore spent.

The test is `measure/heldout-2.yaml`, 40 questions by a writer who read only the CardDemo source. The router's
author has not read them at this commit. They are scored once, with the earlier router on the same
questions for comparison, and both scores are reported whatever they are.

## 2026-12-20T11:56:08Z · 2.1 · A change nobody tuned for, fixed in advance

Briefing version 3 was tuned on the four-change task, so it needs a change it has not seen. A separate
writer who read only the CardDemo source designed one: three record changes with 11 dependents
(`measure/unseen-change.yaml`), among them a screen, user rows typed inside two jobs and a program's own
copy of a record. `grade_unseen` checks them. The engine is the one at 80bc50a and does not change until
the runs are in.

Runs: the request without its last line (`unseen`), five runs each of Haiku, Sonnet and Opus, with and without the
engine. Then the request as written (`unseenasked`), which also asks for the dependents, five runs each of
Haiku and Sonnet. The claim "with the briefing, Haiku does the work of plain Opus" stands if Haiku with
the engine fixes at least as many of the 11 at the median as plain Opus on the same wording. Every run is
reported.

## 2026-12-20T12:30:54Z · 2.3 · The unseen change: the claim about Haiku fails

| Wording | Model | Fixed of 11, without | Fixed of 11, with the engine |
|---|---|---|---|
| short | Haiku | 0 | 8 |
| short | Sonnet | 7 | 10 |
| short | Opus | 11 | 11 |
| as written | Haiku | 9 | 8 |
| as written | Sonnet | 10 | 11 |

By the rule fixed beforehand, "with the briefing, Haiku does the work of plain Opus" does not stand: 8
against 11. All 10 Opus runs were complete and no Haiku run with the engine was. The 18 of 18 on the four-change
task came from tuning on that task. The engine helps small models on a short request, and a request that
asks for the dependents does as much for Haiku without it.

