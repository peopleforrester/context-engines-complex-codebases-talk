<!-- ABOUTME: Front page for the talk repository: what the context engine is, what is here, how to run it. -->
<!-- ABOUTME: Every number quoted here comes from docs/measurement.md. -->

# context-engines-complex-codebases-talk

**Context Engines for Complex Codebases: Catching the Dependency Three Levels Down**

Proposed by Michael Forrester for AI Council 2027, Data Infra for AI, San Francisco, March 23 to 24, 2027.
Status: submitted. Demo and materials in progress for AI Council 2027; the engine, the demo and the
measurements below work today.

Coding agents reason well and still break legacy systems, because the dependency that matters sits
several links away in a file that never mentions the thing being changed. A context engine runs before
every turn. It works out what the request is about and which store can answer it: a dependency graph,
SQL tables, text search or vectors. It hands the agent a short briefing with the chain its change
touches. After the turn it records what the agent learned, once those facts pass a check. Each sub-agent
works on its own in-memory copy of one part of the graph.

## What it did on a legacy codebase

The demo widens one field in AWS CardDemo, a public COBOL application. The change moves later
bytes in the record, and eleven other places depend on their old positions.

**One small change.** Asked only to widen the field, runs that fixed all eleven dependents:

| Model | Without the engine | With the facts | With the facts and an instruction to fix them |
|---|---|---|---|
| Haiku | 0 of 5 | 0 of 5 | 3 of 5 |
| Sonnet | 0 of 5 | 1 of 5 | 4 of 5 |
| Opus | 0 of 3 (fixed 10, reported the last) | 3 of 3 | not run |

**Four changes in one request, 18 dependents.** Runs that fixed all eighteen, and the median cost:

| Model | Without the engine | With the engine |
|---|---|---|
| Haiku | 0 of 5, $0.01 | 5 of 5, $0.06 |
| Sonnet | 0 of 5, $0.05 | 5 of 5, $0.45 |
| Opus | 4 of 5, $1.75 | 5 of 5, $2.36 |

The briefing was improved twice on this second task before these runs. Opus finds nearly everything
unaided, so here the engine's value is that a small model can do the same job.

**Where it falls short.** On 38 questions written by someone who had not seen the engine, its briefings
held 33% of the needed answers, no better than plain text search at 36%. The rules need the request to
name an artifact, and most of those questions describe one instead. The full tables, the method and the
limits are in [docs/measurement.md](docs/measurement.md).

## Talk materials

| Promise | Where |
|---|---|
| Routing rules | [docs/routing.md](docs/routing.md), [config/routing.yaml](config/routing.yaml) |
| Schema and ontology | [docs/schema.md](docs/schema.md), [config/ontology.yaml](config/ontology.yaml) |
| Cypher and SQL for each path | [docs/queries.md](docs/queries.md), [queries](queries) |
| Checklist for your own codebase | [docs/checklist.md](docs/checklist.md) |
| A way to measure what each store brought | [docs/measurement.md](docs/measurement.md), [measure](measure) |
| The legacy codebase demo, with and without the engine | [docs/demo.md](docs/demo.md) |
| Two Claude Code hooks | [docs/hooks.md](docs/hooks.md) |
| A working copy for each sub-agent | [docs/architecture.md](docs/architecture.md) |
| The first live run's failure, reproduced | [docs/learnings.md](docs/learnings.md) |
| The research behind it | [docs/research](docs/research/README.md) |

## Run it

You need [uv](https://docs.astral.sh/uv/), Docker with Compose, and Git. The demo commands that call a
model also need a signed-in [Claude Code](https://code.claude.com/docs).

```bash
git clone https://github.com/peopleforrester/context-engines-complex-codebases-talk
cd context-engines-complex-codebases-talk
docker compose up -d --wait
uv run context-engine load
uv run context-engine check
uv run context-engine brief "Widen TRAN-MERCHANT-ZIP in app/cpy/CVTRA05Y.cpy from 10 to 15 characters."
```

`load` downloads CardDemo at a pinned commit and a small embedding model. `check` prints PASS or FAIL for
each part. `docker compose down --volumes` removes the databases.

Tests: `uv run pytest -m "not live"`. Tests marked `live` call a model and cost under a cent.

## Where things live

This repository holds the engine, the demo and the talk materials. The proposal, the talk outline and
event logistics are kept in separate planning repositories.

## License

[Apache License 2.0](LICENSE). CardDemo is copyright Amazon.com, Inc. or its affiliates, under the same
license; see [NOTICE](NOTICE).
