<!-- ABOUTME: What went wrong while building this engine, how it was found, and what changed. -->
<!-- ABOUTME: Each entry points at the code or test that came out of it. -->

# Learnings

## The graph was incomplete, and looked complete

Comparing the graph with a plain sweep of the source for the same byte positions found these gaps:

- A COBOL program that keeps a whole job, sort positions included, in string constants.
- A file description that repeats the record layout by hand instead of including the copybook.
- A `samples` folder outside the main source tree.
- Transactions defined inside an administration job.
- The export copybook, which receives the widened field through a `MOVE` and cuts it off. A plain agent
  found this one before the graph had it.

A briefing built on an incomplete graph is confident and wrong. `tests/unit/test_extract.py` now
compares the graph with the text sweep.

## Job names are not unique in a schedule

Four schedules use the same `WAITSTEP` and `CLOSEFIL` jobs. Joining their links by job name produced
chains that never run, and storing one link per pair of jobs lost a schedule. Each link now carries its
schedule, and a chain must stay in it.

## The agent's own briefing came back as news

The first prototype saved an agent's restatement of its briefing over the original facts. Refusing
restatements line by line still let through answers that merged two lines. The check now also compares
a fact with everything the briefing said about its subject. One of 15 still got through.
[echo.py](../src/context_engine/echo.py) reproduces it.

## An agent reported an edit it had not made

One of ten sub-agents described its change in detail, with line numbers, and the file was untouched.
The evidence check passed, because the cited line exists and mentions the same key. Text cannot prove
that work was done. The orchestrator now compares the files.

## A warning is not a fix

With a short request, agents told the user about all 11 dependents and changed none of them. Facts do not
assign the fix to anyone. One sentence in the briefing that says so took Haiku from 0 to 3 complete runs
of five, and Sonnet from 1 to 4.

## The instruction can hide work from a strong model

That sentence first named only byte positions. One dependent was a receiving field that had become too
short, and Opus, which mostly fixes it unaided, reported it and left it alone. The instruction now names
every kind of fact in the briefing and says the list may be incomplete.

## A fixed budget drops the rare fact

With four changes in one request, the briefing filled up with byte positions and cut two single-line facts
from the end. Every Haiku and Sonnet run missed one of them. The budget now grows with the number of
layouts a request changes. The line "50 more not shown" had been there, and nobody acted on it.

## The author's own questions flatter the router

The engine held 82% of what the author's questions needed and 33% on questions by a writer who had not
seen it. The rules had learned the author's phrasing. Have someone else write the test before trusting a
router.

## Strong models close much of the gap

Opus found nearly every dependent with Grep and Read, even with four changes at once. The engine paid off
on smaller models, on short requests and in cost. Measure your own model before building one.

## Postgres could do all of it here

Every graph question has a SQL twin with the same rows. The graph database made the queries shorter and
gives each sub-agent a local copy that runs the same files. It did not make the answers better.

## Small things that cost time

- Token estimates based on English were off by half for text full of names and numbers.
- Postgres `ts_rank` ignores word rarity. BM25 is written out in
  [search_words.sql](../queries/sql/search_words.sql).
- The word "count" in a request also matched inside `WS-REJECT-COUNT`. Rule words must now stand alone.
