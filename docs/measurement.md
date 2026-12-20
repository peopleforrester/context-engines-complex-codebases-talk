<!-- ABOUTME: What was measured, how, and what it shows, including where the engine did not help. -->
<!-- ABOUTME: `context-engine report` writes the tables from results/; a test fails if they differ. -->

# Measurement

All runs are from 2026-12-19 and 2026-12-20 on CardDemo at commit `59cc6c2`. Raw results, including
every agent's final message and patch, are in [results](../results). These are small samples on one
codebase. They show how this engine behaved here and do not rank the database products.

## Summary

- **On a short request, the briefing helps small models.** On a change the engine had never seen, with 11
  dependents, Haiku went from fixing none to a median of 8, and Sonnet from 7 to 10.
- **It does not turn Haiku into Opus.** Plain Opus fixed all 11 in every run. An earlier task had
  suggested otherwise: Haiku fixed 18 of 18 in all five runs. The briefing had been improved twice on that
  task, and the result did not carry over.
- **Asking for the dependents does as much.** With one more sentence in the request, Haiku fixed 9 of the 11
  without the engine and 8 with it. Sonnet fixed 10 and 11.
- **Opus does not need the engine here.** A test fixed in advance ([decisions.md](../decisions.md))
  asked whether Opus misses dependents on its own when four changes arrive together. It mostly does not:
  one of ten plain runs left any of the 18 unfixed, and none of five on the unseen change.
- **Facts alone were not enough.** Given only the facts, Haiku and Sonnet reported the 11 dependents of a
  smaller change and fixed all of them in one of ten runs. One added instruction raised that to seven of
  ten.
- **A badly worded instruction made Opus worse.** It named byte positions and left out a receiving field
  that had become too short. Opus then left that field alone in nine of ten short runs, against one of
  five without the engine.
- **The router is ahead of text search by a little on new questions.** It held 51% of what 40 unseen
  questions needed, and text search held 47%. On the author's own questions it holds 90%. An earlier router
  that needed a name in the request held 44%.

## Same change, with and without the engine

The change widens `TRAN-MERCHANT-ZIP` in a copybook from 10 to 15 characters and keeps the record at
350 bytes. Every field after it moves by five bytes. Eleven places depend on those positions, most
of them in files that never name the copybook. [The demo page](demo.md) lists them.

Every arm runs Claude Code in a fresh copy with the same tools (Read, Grep, Glob, Edit). The engine arms
add the read hook. The briefing had four forms, and a run keeps the label of the form it got:

| Label | Briefing |
|---|---|
| facts only | The dependency facts, with no word on what to do with them |
| version 1 | Adds an instruction: every byte position the change moves is part of it, so update each one now |
| version 2 | A larger budget when one request changes several layouts |
| version 3 | The instruction also names second layouts and short receiving fields, and says to keep searching |

 Two wordings are used: short, as a developer might type it, and thorough, which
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
| short | haiku | version 1 | 5 | 11 (10 to 11) | 11 | 3 of 5 | 5 of 5 | 39 (32 to 49) | 78 (65 to 124) | 0.021 (0.014 to 0.031) |
| short | sonnet | no | 5 | 0 | 0 | 0 of 5 | 0 of 5 | 4 | 5 (5 to 6) | 0.018 (0.016 to 0.026) |
| short | sonnet | facts only | 5 | 0 (0 to 11) | 11 | 1 of 5 | 5 of 5 | 4 (3 to 30) | 13 (12 to 45) | 0.037 (0.035 to 0.194) |
| short | sonnet | version 1 | 5 | 11 (10 to 11) | 11 | 4 of 5 | 5 of 5 | 27 (24 to 35) | 44 (41 to 57) | 0.171 (0.162 to 0.224) |
| short | opus | no | 3 | 10 | 11 | 0 of 3 | 3 of 3 | 38 (38 to 49) | 62 (59 to 75) | 0.658 (0.630 to 0.741) |
| short | opus | facts only | 3 | 11 | 11 | 3 of 3 | 3 of 3 | 64 (54 to 68) | 103 (87 to 106) | 1.048 (0.774 to 1.069) |
| thorough | haiku | no | 5 | 10 (9 to 11) | 10 (10 to 11) | 2 of 5 | 2 of 5 | 58 (52 to 82) | 185 (168 to 243) | 0.065 (0.045 to 0.151) |
| thorough | haiku | facts only | 5 | 11 | 11 | 5 of 5 | 5 of 5 | 61 (60 to 69) | 202 (179 to 250) | 0.054 (0.049 to 0.175) |
| thorough | sonnet | no | 5 | 11 (7 to 11) | 11 (9 to 11) | 3 of 5 | 3 of 5 | 39 (25 to 43) | 68 (56 to 89) | 0.302 (0.227 to 0.440) |
| thorough | sonnet | facts only | 5 | 11 | 11 | 5 of 5 | 5 of 5 | 37 (35 to 43) | 70 (56 to 75) | 0.280 (0.234 to 0.305) |
| thorough | opus | no | 3 | 11 | 11 | 3 of 3 | 3 of 3 | 61 (58 to 70) | 105 (96 to 111) | 1.240 (1.064 to 1.323) |
| thorough | opus | facts only | 3 | 11 | 11 | 3 of 3 | 3 of 3 | 71 (69 to 75) | 115 (110 to 125) | 1.375 (1.275 to 1.409) |
<!-- end -->

The instruction costs time and money, because the agent now does the work: a short Haiku run went from 15
to 78 seconds and from $0.003 to $0.021. To have the engine report and change nothing, remove `advice`
from the rule in [routing.yaml](../config/routing.yaml).

Three runs at a time shared one machine, so read the seconds as rough. The briefing for this change is
about 2,600 tokens and takes under 0.1 seconds to build.

## Four changes in one request

The harder task asks for four record changes at once: the ZIP code above, a status byte in the card
cross-reference, a longer transaction category and a brand code on the card record. Together they have
18 dependents. `grade_release` in [grader.py](../src/context_engine/grader.py) checks them from the files.
The task, the grader and the number of runs were committed before the first run.

<!-- table:release -->
| Wording | Model | Engine | Runs | Fixed, of 18 | Fixed or named, of 18 | Runs with all 18 fixed | Runs with all 18 fixed or named | Turns | Seconds | Cost, $ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| short | haiku | no | 5 | 0 | 0 (0 to 1) | 0 of 5 | 0 of 5 | 13 (13 to 16) | 26 (20 to 44) | 0.005 (0.004 to 0.008) |
| short | haiku | version 1 | 5 | 16 (16 to 17) | 17 (16 to 18) | 0 of 5 | 2 of 5 | 60 (54 to 70) | 173 (154 to 221) | 0.043 (0.033 to 0.127) |
| short | haiku | version 2 | 5 | 17 | 18 | 0 of 5 | 5 of 5 | 62 (53 to 66) | 133 (125 to 191) | 0.031 (0.030 to 0.043) |
| short | haiku | version 3 | 5 | 18 | 18 | 5 of 5 | 5 of 5 | 80 (70 to 86) | 233 (191 to 247) | 0.058 (0.046 to 0.095) |
| short | sonnet | no | 5 | 0 | 0 | 0 of 5 | 0 of 5 | 13 | 14 (13 to 15) | 0.051 (0.049 to 0.053) |
| short | sonnet | version 1 | 5 | 16 (15 to 16) | 16 (16 to 17) | 0 of 5 | 0 of 5 | 49 (42 to 53) | 82 (69 to 100) | 0.298 (0.266 to 0.380) |
| short | sonnet | version 2 | 5 | 17 (16 to 17) | 18 (17 to 18) | 0 of 5 | 4 of 5 | 43 (38 to 49) | 69 (60 to 79) | 0.268 (0.239 to 0.334) |
| short | sonnet | version 3 | 5 | 18 | 18 | 5 of 5 | 5 of 5 | 61 (53 to 71) | 110 (95 to 128) | 0.448 (0.364 to 0.500) |
| short | opus | no | 5 | 18 (16 to 18) | 18 (17 to 18) | 4 of 5 | 4 of 5 | 88 (77 to 98) | 141 (117 to 146) | 1.750 (1.554 to 2.313) |
| short | opus | version 1 | 5 | 17 (17 to 18) | 18 | 1 of 5 | 5 of 5 | 89 (82 to 101) | 139 (130 to 156) | 2.248 (2.058 to 2.549) |
| short | opus | version 2 | 5 | 17 | 18 (17 to 18) | 0 of 5 | 4 of 5 | 80 (78 to 86) | 123 (119 to 128) | 1.873 (1.779 to 1.974) |
| short | opus | version 3 | 5 | 18 | 18 | 5 of 5 | 5 of 5 | 103 (95 to 115) | 151 (149 to 183) | 2.357 (2.093 to 2.550) |
| thorough | haiku | no | 5 | 18 (16 to 18) | 18 (17 to 18) | 3 of 5 | 4 of 5 | 85 (81 to 97) | 302 (281 to 350) | 0.289 (0.272 to 0.299) |
| thorough | haiku | version 1 | 5 | 17 (17 to 18) | 18 (17 to 18) | 2 of 5 | 4 of 5 | 96 (74 to 111) | 345 (263 to 381) | 0.297 (0.193 to 0.436) |
| thorough | haiku | version 2 | 5 | 18 | 18 | 5 of 5 | 5 of 5 | 82 (76 to 99) | 314 (265 to 367) | 0.259 (0.141 to 0.286) |
| thorough | sonnet | no | 5 | 17 (13 to 18) | 17 (13 to 18) | 2 of 5 | 2 of 5 | 75 (58 to 77) | 149 (120 to 164) | 0.614 (0.480 to 0.672) |
| thorough | sonnet | version 1 | 5 | 18 (17 to 18) | 18 (17 to 18) | 4 of 5 | 4 of 5 | 73 (57 to 77) | 147 (123 to 152) | 0.679 (0.476 to 0.731) |
| thorough | sonnet | version 2 | 5 | 18 (17 to 18) | 18 | 4 of 5 | 5 of 5 | 80 (73 to 86) | 136 (124 to 169) | 0.621 (0.539 to 0.729) |
| thorough | opus | no | 5 | 18 | 18 | 5 of 5 | 5 of 5 | 105 (97 to 127) | 175 (151 to 206) | 2.852 (2.753 to 3.007) |
| thorough | opus | version 1 | 5 | 18 | 18 | 5 of 5 | 5 of 5 | 107 (100 to 111) | 183 (154 to 187) | 2.737 (2.577 to 3.190) |
<!-- end -->

- With version 1 on the short request, every Haiku and Sonnet run missed the statement layout, and eight
  of ten missed the export field. Both facts had been cut from the briefing to fit its budget. Version 2
  restored them.
- With version 2, all 15 short runs left the export field too short, and 14 of them told the user.
  Version 3 fixed the instruction that caused this.
- On the thorough request, version 1 did not help Haiku: two of five runs were complete, against three of
  five without the engine. With version 2 all five were.
- Asking carefully is the cheap alternative. With no engine, the thorough wording took Haiku from none to
  three complete runs of five, at $0.29 a run.
- Versions 2 and 3 were written after seeing these runs, so the next section tests version 3 on an
  unseen change.

## An unseen change

A separate writer, a model told to read only the CardDemo source, designed three other record changes and
listed their 11 dependents ([unseen-change.yaml](../measure/unseen-change.yaml)). The grader, the
runs and the rule for reading them were committed before the first run, and the engine was not changed. "As written" is the writer's
request. "Short" leaves out its last line, "Please make the changes, and fix whatever else in the code
base has to change with them."

<!-- table:unseen -->
| Wording | Model | Engine | Runs | Fixed, of 11 | Fixed or named, of 11 | Runs with all 11 fixed | Runs with all 11 fixed or named | Turns | Seconds | Cost, $ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| short | haiku | no | 5 | 0 | 8 (2 to 8) | 0 of 5 | 0 of 5 | 11 (10 to 15) | 16 (11 to 25) | 0.005 (0.003 to 0.007) |
| short | haiku | version 3 | 5 | 8 (5 to 9) | 10 | 0 of 5 | 0 of 5 | 47 (37 to 53) | 124 (99 to 140) | 0.032 (0.028 to 0.039) |
| short | sonnet | no | 5 | 7 (2 to 7) | 9 | 0 of 5 | 0 of 5 | 36 (19 to 44) | 53 (32 to 55) | 0.233 (0.125 to 0.267) |
| short | sonnet | version 3 | 5 | 10 (9 to 10) | 10 (10 to 11) | 0 of 5 | 2 of 5 | 55 (53 to 61) | 93 (83 to 101) | 0.385 (0.382 to 0.439) |
| short | opus | no | 5 | 11 | 11 | 5 of 5 | 5 of 5 | 63 (60 to 67) | 106 (95 to 111) | 1.646 (1.427 to 1.797) |
| short | opus | version 3 | 5 | 11 | 11 | 5 of 5 | 5 of 5 | 62 (59 to 69) | 105 (100 to 105) | 1.668 (1.268 to 1.729) |
| as written | haiku | no | 5 | 9 (9 to 11) | 10 (9 to 11) | 1 of 5 | 1 of 5 | 61 (54 to 64) | 200 (141 to 242) | 0.075 (0.039 to 0.133) |
| as written | haiku | version 3 | 5 | 8 (8 to 10) | 10 | 0 of 5 | 0 of 5 | 58 (53 to 67) | 191 (184 to 221) | 0.063 (0.048 to 0.105) |
| as written | sonnet | no | 5 | 10 (9 to 10) | 10 (10 to 11) | 0 of 5 | 1 of 5 | 52 (49 to 66) | 82 (76 to 121) | 0.379 (0.331 to 0.569) |
| as written | sonnet | version 3 | 5 | 11 (9 to 11) | 11 (10 to 11) | 3 of 5 | 3 of 5 | 58 (48 to 71) | 105 (82 to 118) | 0.476 (0.375 to 0.509) |
<!-- end -->

- The rule fixed in advance was that Haiku with the engine should match plain Opus at the median. It
  fixed 8 and Opus fixed 11, so the claim fails.
- No Haiku run with the engine was complete, on either wording. One of five without it was, when asked for
  the dependents.
- The engine does not know every kind of dependent. It had nothing on user records typed inside two jobs
  or on a screen field that had to move, and these are most of what the small models left.
- On Opus the engine changed neither the result nor the cost.

## Each store alone

Forty questions, eight of each type, written with their answers before any was scored
([questions.yaml](../measure/questions.yaml)). The score is the share of the needed names that appear
in the context, within the same budget of 3,200 tokens for every arm. For an unanswerable question the
right context is empty.

<!-- table:stores -->
| Arm | chain | lookup | meaning | aggregate | unanswerable | all | tokens | median ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| graph alone | 1.00 | 0.62 | 0.00 | 1.00 | 1.00 | 0.72 | 288 | 6 |
| SQL alone | 1.00 | 0.62 | 0.00 | 1.00 | 1.00 | 0.72 | 288 | 3 |
| search alone | 0.66 | 0.62 | 0.50 | 0.28 | 0.00 | 0.41 | 2853 | 12 |
| vectors alone | 0.27 | 0.36 | 1.00 | 0.22 | 0.12 | 0.40 | 2834 | 26 |
| engine | 1.00 | 1.00 | 0.88 | 1.00 | 0.62 | 0.90 | 1321 | 41 |
<!-- end -->

- The graph and SQL arms score the same because their queries return the same rows. SQL was faster at
  this size.
- "Search alone" gets exact matches for code-like names first, then passages ranked with BM25. It is
  Postgres, and says nothing about Elasticsearch or OpenSearch.
- The router was tuned on these questions, so read the engine's row as a best case.
- The engine stays silent on five of the eight questions with no answer. All five name a product the
  repository never mentions.
- The vector index is approximate, so that arm's aggregate score moved between 0.09 and 0.22 across
  rebuilds.

## Held-out questions

The questions above were written by the author of the rules. Two sets came from separate writers, models
told to read only the CardDemo source. Each set was scored once, and these are those first scores.

**First set, 38 questions** ([heldout.yaml](../measure/heldout.yaml)), with a router that needed a name
in the request:

<!-- table:heldout -->
| Arm | files | chain | lookup | meaning | aggregate | unanswerable | all | tokens | median ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| graph alone | 0.33 | 0.39 | 0.17 | 0.00 | 0.17 | 1.00 | 0.34 | 178 | 2 |
| SQL alone | 0.33 | 0.39 | 0.17 | 0.00 | 0.17 | 1.00 | 0.34 | 178 | 2 |
| search alone | 0.59 | 0.48 | 0.50 | 0.50 | 0.00 | 0.00 | 0.36 | 2868 | 27 |
| vectors alone | 0.30 | 0.45 | 0.67 | 0.42 | 0.00 | 0.00 | 0.31 | 2819 | 38 |
| engine | 0.46 | 0.39 | 0.50 | 0.08 | 0.17 | 0.33 | 0.33 | 1181 | 21 |
<!-- end -->

19 of its 32 answerable questions name no artifact: "someone's account balance is off in the account
master". The engine held 24% on those and 46% on the rest.

**Second set, 40 questions** ([heldout-2.yaml](../measure/heldout-2.yaml)). The
router now matches a description against comments and documents, and searches inside a named file. It was tuned on the first set and committed
before the second was scored. The earlier router ran on the same questions:

<!-- table:heldout2 -->
| Arm | files | chain | lookup | meaning | aggregate | unanswerable | all | tokens | median ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| graph alone | 0.35 | 0.31 | 0.14 | 0.00 | 0.33 | 1.00 | 0.35 | 257 | 3 |
| SQL alone | 0.35 | 0.31 | 0.14 | 0.00 | 0.33 | 1.00 | 0.35 | 257 | 2 |
| search alone | 0.56 | 0.42 | 1.00 | 0.50 | 0.22 | 0.00 | 0.47 | 2863 | 31 |
| vectors alone | 0.25 | 0.37 | 0.71 | 0.67 | 0.04 | 0.00 | 0.35 | 2812 | 44 |
| engine, earlier router | 0.44 | 0.45 | 0.29 | 0.50 | 0.33 | 0.67 | 0.44 | 1146 | 38 |
| engine | 0.88 | 0.64 | 0.57 | 0.33 | 0.33 | 0.17 | 0.51 | 2048 | 111 |
<!-- end -->

- The gain is in following files (0.88 against 0.56 for text search) and other chains.
- It costs silence. The engine offered something on five of the six questions with no answer, where the
  earlier router did on two. Similarity scores for questions with and without an answer overlap, so no
  cutoff separates them.
- On single facts, text search is better: 1.00 against 0.57. The rules sent several of those questions to the
  graph, which does not hold the fact.
- Without the six unanswerable questions, the engine held 57% and text search 55%. On 40 questions that is
  no real difference.
- A briefing is a starting point, and an agent can still search after it. This score says how often the
  briefing alone would have been enough.

## With a full, narrow or missing ontology

The 16 chain and lookup questions, graph only. "Narrow" knows programs, copybooks and fields, and
leaves out files, jobs and schedules. "No ontology" returns everything within three links.

<!-- table:ontology -->
| Graph with | chain | lookup | all | tokens | median ms |
| --- | --- | --- | --- | --- | --- |
| full ontology | 1.00 | 0.62 | 0.81 | 639 | 5 |
| no ontology | 0.86 | 0.56 | 0.71 | 2599 | 18 |
| narrow ontology | 0.21 | 0.25 | 0.23 | 168 | 5 |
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

- One codebase of about 44,000 lines of COBOL, copybooks and JCL, three graded tasks, and three to five
  runs per cell.
- The author wrote the questions, the rules and the extractor. After a first scoring, in which the
  engine reached 0.74, four things changed and the same questions were scored again: a fault in
  schedule extraction was fixed, text search got BM25 ranking, the vector cutoff was set from the
  calibration questions, and the engine returned up to twelve passages instead of six. The rule for files
  came later. The held-out score is the one to trust.
- A trial of the plain arm found one dependent that the author's list had missed: the export copybook.
  It was added to the graph and the grader before the recorded runs.
- The agents cannot compile or run the COBOL, and neither does the grader.

## Run it yourself

```bash
uv run context-engine measure
uv run context-engine demo --model haiku --task short --runs 5
uv run context-engine demo --model haiku --task release --runs 5
uv run context-engine demo --model haiku --task unseen --runs 5
uv run context-engine echo --runs 5
uv run context-engine lanes --model haiku
uv run context-engine report
```
