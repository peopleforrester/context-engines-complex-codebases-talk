<!-- ABOUTME: What was measured, how, and what it shows, including where the engine did not help. -->
<!-- ABOUTME: `context-engine report` writes the tables from results/; a test fails if they differ. -->

# Measurement

All runs are from 2026-12-19 on CardDemo at commit `59cc6c2`. Raw results, including every agent's
final message and patch, are in [results](../results). These are small samples on one codebase. They
show how this engine behaved here and do not rank the database products.

## Summary

- **Short request, smaller models: the engine decided the outcome.** Asked only to widen the field,
  Haiku and Sonnet edited the copybook and stopped. Without the engine they named 1 and 0 of the 11
  dependents; with it, 11 at the median. In nine of those ten engine runs they reported the
  dependents and left the fixes to the user.
- **Careful request: the engine removed the misses.** Told to find everything that breaks, plain Haiku
  and Sonnet fixed all 11 in five of ten runs. With the engine all ten runs did. In two of its five
  plain runs, Sonnet left both timestamp indexes pointing at the old bytes, three levels from the
  copybook. In one of them it listed both files as needing no change.
- **Opus did not need it.** Without the engine it fixed all 11 on the careful request, and fixed 10 and
  flagged the last on the short one. The engine made its runs longer and, at the median, more
  expensive.
- **No single store answered everything.** The routed engine held 80% of what 40 questions needed; the
  best single store held 70%.

## Same change, with and without the engine

The change widens `TRAN-MERCHANT-ZIP` in a copybook from 10 to 15 characters and keeps the record at
350 bytes. Every field after it moves by five bytes. Eleven places depend on those positions, most
of them in files that never name the copybook. [The demo page](demo.md) lists them.

Both arms run Claude Code in a fresh copy with the same tools (Read, Grep, Glob, Edit). The engine arm
adds the read hook. Two wordings are used: short, as a developer might type it, and thorough, which
asks for every other change the repository needs. The prompts are in
[demo.py](../src/context_engine/demo.py).

The [grader](../src/context_engine/grader.py) computes the expected positions from the edited copybook
and checks each place in the files. It does not use the graph. "Named" means
the final message mentions the file. It suits the short request, where reporting a dependent is a fair
answer. It is generous to a wrong answer such as "needs no change", so judge the thorough request by
what was fixed. Cells show the median, with the range in parentheses.

<!-- table:demo -->
| Wording | Model | Engine | Runs | Fixed, of 11 | Fixed or named, of 11 | Runs with all 11 fixed | Runs with all 11 fixed or named | Turns | Seconds | Cost, $ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| short | haiku | no | 5 | 0 | 1 | 0 of 5 | 0 of 5 | 5 | 9 (7 to 13) | 0.002 (0.002 to 0.003) |
| short | haiku | facts only | 5 | 0 | 11 (10 to 11) | 0 of 5 | 3 of 5 | 4 | 15 (12 to 18) | 0.003 (0.002 to 0.003) |
| short | sonnet | no | 5 | 0 | 0 | 0 of 5 | 0 of 5 | 4 | 5 (5 to 6) | 0.018 (0.016 to 0.026) |
| short | sonnet | facts only | 5 | 0 (0 to 11) | 11 | 1 of 5 | 5 of 5 | 4 (3 to 30) | 13 (12 to 45) | 0.037 (0.035 to 0.194) |
| short | opus | no | 3 | 10 | 11 | 0 of 3 | 3 of 3 | 38 (38 to 49) | 62 (59 to 75) | 0.658 (0.630 to 0.741) |
| short | opus | facts only | 3 | 11 | 11 | 3 of 3 | 3 of 3 | 64 (54 to 68) | 103 (87 to 106) | 1.048 (0.774 to 1.069) |
| thorough | haiku | no | 5 | 10 (9 to 11) | 10 (10 to 11) | 2 of 5 | 2 of 5 | 58 (52 to 82) | 185 (168 to 243) | 0.065 (0.045 to 0.151) |
| thorough | haiku | facts only | 5 | 11 | 11 | 5 of 5 | 5 of 5 | 61 (60 to 69) | 202 (179 to 250) | 0.054 (0.049 to 0.175) |
| thorough | sonnet | no | 5 | 11 (7 to 11) | 11 (9 to 11) | 3 of 5 | 3 of 5 | 39 (25 to 43) | 68 (56 to 89) | 0.302 (0.227 to 0.440) |
| thorough | sonnet | facts only | 5 | 11 | 11 | 5 of 5 | 5 of 5 | 37 (35 to 43) | 70 (56 to 75) | 0.280 (0.234 to 0.305) |
| thorough | opus | no | 3 | 11 | 11 | 3 of 3 | 3 of 3 | 61 (58 to 70) | 105 (96 to 111) | 1.240 (1.064 to 1.323) |
| thorough | opus | facts only | 3 | 11 | 11 | 3 of 3 | 3 of 3 | 71 (69 to 75) | 115 (110 to 125) | 1.375 (1.275 to 1.409) |
<!-- end -->

Three runs at a time shared one machine, so read the seconds as rough. The briefing for this change is
about 2,600 tokens and takes under 0.1 seconds to build.

## Each store alone

Forty questions, eight of each type, written with their answers before any was scored
([questions.yaml](../measure/questions.yaml)). The score is the share of the needed names that appear
in the context, within the same budget of 3,200 tokens for every arm. For an unanswerable question the
right context is empty.

<!-- table:stores -->
| Arm | chain | lookup | meaning | aggregate | unanswerable | all | tokens | median ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| graph alone | 0.88 | 0.62 | 0.00 | 1.00 | 1.00 | 0.70 | 253 | 5 |
| SQL alone | 0.88 | 0.62 | 0.00 | 1.00 | 1.00 | 0.70 | 253 | 2 |
| search alone | 0.66 | 0.62 | 0.50 | 0.28 | 0.00 | 0.41 | 2853 | 30 |
| vectors alone | 0.27 | 0.36 | 1.00 | 0.09 | 0.12 | 0.37 | 2831 | 35 |
| engine | 0.88 | 1.00 | 0.62 | 1.00 | 0.50 | 0.80 | 1006 | 15 |
<!-- end -->

- The graph and SQL arms score the same because their queries return the same rows. SQL was faster at
  this size.
- "Search alone" gets exact matches for code-like names first, then passages ranked with BM25. It is
  Postgres, and says nothing about Elasticsearch or OpenSearch.
- The engine scores below vectors alone on meaning. Its cutoff, set on 12 separate calibration
  questions, returned nothing for three answerable questions. The same cutoff kept it silent on four of
  eight questions with no answer, where vectors alone kept silent on one.
- The engine misses "Which jobs read the files that CBTRN02C writes?" completely. No rule recognizes
  that question, so it gets a plain description of the program.
- The vector index is approximate, so that arm's aggregate score moved between 0.09 and 0.22 across
  rebuilds.

## With a full, narrow or missing ontology

The 16 chain and lookup questions, graph only. "Narrow" knows programs, copybooks and fields, and
leaves out files, jobs and schedules. "No ontology" returns everything within three links.

<!-- table:ontology -->
| Graph with | chain | lookup | all | tokens | median ms |
| --- | --- | --- | --- | --- | --- |
| full ontology | 0.88 | 0.62 | 0.75 | 552 | 6 |
| no ontology | 0.86 | 0.56 | 0.71 | 2598 | 16 |
| narrow ontology | 0.21 | 0.25 | 0.23 | 152 | 4 |
<!-- end -->

A narrow ontology did worse than none. Leaving the ontology out cost little accuracy and about five
times the tokens.

## What the write path saves

Three facts are recorded. A live agent is asked what it knows, answers from its briefing, and its
answer goes through the write path. It learned nothing, so nothing should be saved.

<!-- table:echo -->
| Write path | Live replies | Recorded facts overwritten by a restatement |
| --- | --- | --- |
| No checks | 10 | 30 of 30 |
| Echo check, one briefing line at a time | 5 | 5 of 15 |
| Echo check, all lines about the subject together | 5 | 1 of 15 |
<!-- end -->

The five replies that showed the weakness of the line-by-line check led to the second version, which
was tested on five new replies.

## One change, ten sub-agents

Each sub-agent owns the files of one lane and has its own in-memory working copy.

<!-- table:lanes -->
| Model | Sub-agents | Fixed, of 11 | Edits outside a lane | Facts written | Facts refused | Largest working copy, bytes | Cost, $ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| haiku | 10 | 11 | 0 | 26 | 2 | 238,245 | 0.05 |
| sonnet-without-edit-check | 10 | 10 | 0 | 24 | 1 | 238,330 | 0.35 |
| sonnet | 10 | 11 | 0 | 27 | 5 | 238,222 | 0.37 |
<!-- end -->

In the run named `sonnet-without-edit-check`, one sub-agent reported an edit it had not made, and the
false fact was stored. Facts from a sub-agent whose files are unchanged are now refused.

## Cost of writing

Extraction with `claude-haiku-5-5` cost $0.0008 per turn on average over 40
turns, from $0.0004 to $0.0013. Two of the 40 cost more than a tenth of a cent.

## Token estimates

Sizes are estimated at 1.5 characters a token. Three briefings measured through Claude Code held 1.3
to 1.8 characters a token; plain English measured the same way held 3.3. Names, paths and numbers are
expensive, so a briefing costs about twice what a word count suggests.

## Limits

- One codebase of about 44,000 lines of COBOL, copybooks and JCL, one graded change, and three to five
  runs per cell.
- The author wrote the questions, the rules and the extractor. After a first scoring, in which the
  engine reached 0.74, four things changed and the same questions were scored again: a fault in
  schedule extraction was fixed, text search got BM25 ranking, the vector cutoff was set from the
  calibration questions, and the engine returned up to twelve passages instead of six. There is no
  separate held-out set.
- A trial of the plain arm found one dependent that the author's list had missed: the export copybook.
  It was added to the graph and the grader before the recorded runs.
- The agents cannot compile or run the COBOL, and neither does the grader.

## Run it yourself

```bash
uv run context-engine measure
uv run context-engine demo --model haiku --task short --runs 5
uv run context-engine echo --runs 5
uv run context-engine lanes --model haiku
uv run context-engine report
```
