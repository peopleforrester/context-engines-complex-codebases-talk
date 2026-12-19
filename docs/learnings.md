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

With a short request, agents told the user about all 11 dependents and changed none of them. For a
single developer that may be right. For an unattended agent, the request has to say what to do with
dependents.

## Strong models close much of the gap

Opus found every dependent with Grep and Read. The engine paid off on smaller models, on short
requests, and in consistency from run to run. Measure your own model before building one.

## Postgres could do all of it here

Every graph question has a SQL twin with the same rows. The graph database made the queries shorter and
gives each sub-agent a local copy that runs the same files. It did not make the answers better.

## Small things that cost time

- Token estimates based on English were off by half for text full of names and numbers.
- Postgres `ts_rank` ignores word rarity. BM25 is written out in
  [search_words.sql](../queries/sql/search_words.sql).
- The word "count" in a request also matched inside `WS-REJECT-COUNT`. Rule words must now stand alone.
