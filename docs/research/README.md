<!-- ABOUTME: Index of the research behind the talk: which note supports which part of the engine. -->
<!-- ABOUTME: Notes are dated readings with evidence labels; corrections are applied in place. -->

# Research behind the talk

Eleven notes, each read from its sources on 2026-12-19, and one record of local prototype
runs from 2026-12-05. Claims carry a label (peer-reviewed, preprint, official docs, vendor,
community, reasoning) and a link. Where a source was read only in part, the note says so.

| Part of the talk | Note | What it settles |
|---|---|---|
| The whole design | [design-outline](design-outline.md) | The hypothesis, the four parts and the limits |
| Ontology | [ontology-evidence](ontology-evidence.md) | Helps when it covers the questions; discards relations when too narrow |
| Graph | [graph-use-cases-and-landscape](graph-use-cases-and-landscape.md) | Where a graph wins, ties and loses |
| Vector search | [vector-multi-hop-evidence](vector-multi-hop-evidence.md) | Accuracy by hop count |
| Text search | [search-engine-multi-hop-evidence](search-engine-multi-hop-evidence.md) | What search engines can and cannot follow |
| SQL | [sql-multi-hop-evidence](sql-multi-hop-evidence.md) | Recursive queries work; path syntax is thin |
| Brief before the turn | [deterministic-context-evidence](deterministic-context-evidence.md) | Injection fixes adoption; it does not beat agentic search in general |
| Working copies | [pull-push-lanes-evidence](pull-push-lanes-evidence.md) | Pull, work, check, push as optimistic concurrency |
| Prior art | [december-results-and-routing-prior-art](december-results-and-routing-prior-art.md), [aws-context](aws-context.md) | Who already routes, and what is not new here |
| Why now | [retrieval-failure-zeitgeist](retrieval-failure-zeitgeist.md) | Retrieval failure and legacy modernization |
| The hooks | [prototype-measurements](prototype-measurements.md) | Cost per turn and the echo failure |

## Three findings that argue against the design

1. Strong models searching raw logs by tool matched or beat purpose-built memory in one
   community study, and Anthropic's own guidance is a hybrid of upfront and just-in-time
   context ([december](december-results-and-routing-prior-art.md),
   [deterministic](deterministic-context-evidence.md)).
2. Combining graph and text evidence beat choosing between them in Han et al., so a pure
   router leaves accuracy unused ([landscape](graph-use-cases-and-landscape.md)).
3. Single agents matched or beat multi-agent systems on the newest models, so per-agent
   working copies need a reason such as scope or isolation
   ([december](december-results-and-routing-prior-art.md)).

The measurements in `docs/measurement.md` test this repository's engine, not these papers.
