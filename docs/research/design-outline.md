---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Outline of the author's context engine paper and talk: an engine, not the agent, reasons about which context and which store each turn needs. -->
<!-- ABOUTME: Written for beginners who move to intermediate; each claim names the 2026-12-19 research note that holds its source and read date. -->

# Outline: the context engine paper

Talk title: **Context Engines for Complex Codebases: Catching the Dependency Three Levels Down**

Reader: developers trying to get their agents to do complex tasks. The day
they pick this up they are stuck because the agent cannot hold context and
stay focused across the work. They have already tried the obvious fix, a
bigger context window, and it did not help: Chroma tested 18 models and
found performance "consistently degrades with increasing input length"
(2025, vendor research), and models miss what sits in the middle of a long
input (Liu et al., "Lost in the Middle", TACL).

Level: beginners who leave able to build at an intermediate level. The
test for every section: a developer new to AI agents can follow it. A part
that cannot be explained at that level gets cut or simplified.

Research behind it, all read 2026-12-19, in this folder:

- `ontology-evidence.md`, with its correction on OG-RAG
- `deterministic-context-evidence.md`
- `pull-push-lanes-evidence.md`
- `graph-use-cases-and-landscape.md`, with its corrections
- `aws-context.md`
- `search-engine-multi-hop-evidence.md`
- `sql-multi-hop-evidence.md`
- `vector-multi-hop-evidence.md`
- `december-results-and-routing-prior-art.md`

## The one idea

A model answers only from what is in front of it at that moment. Today the
agent gathers that itself, and it often gathers the wrong thing or nothing
at all. A context engine is a step that runs before every turn, reasons
about what this question needs and which store holds it, and hands the
model the right briefing. The engine forces the right things in, not
everything.

## The claim, stated as a hypothesis

The evidence points to this design, and no one has tested it end to end.
The paper presents the evidence, the design it leads to, and the experiment
that tests it.

## Opening: the search that cannot find what you know exists

The author's framing, 2026-12-19. Each industry line below is checked in
`retrieval-failure-zeitgeist.md`, with its source and label.

- Everyone has lived this. You know the document exists. You are sure
  "retrieval" is in the title. Google Docs has not found it yet, or it is in
  OneDrive, or you misspelled "retrieval" and search does not catch it. You
  cannot find it to save your life. (SharePoint's docs confirm exact-term
  matching and suffix-only wildcards; the Drive API matches name prefixes
  only. No official figure exists for indexing delay, so the talk tells it
  as experience, not as a number.)
- It is an old problem. In 1998 Brin and Page wrote that in November 1997
  only one of the top four search engines could find itself. Even Google
  still gets it wrong: Google acknowledged AI Overviews errors in 2024. Atlassian's own
  launch post for Rovo search called workplace search "a scavenger hunt".
- The cost is real: McKinsey put the time knowledge workers spend searching
  for information at nearly 20 percent of the workweek (2012), and Gartner
  found 47 percent of 4,861 digital workers struggle to find the information
  they need (2022, reported in press).
- Agents live it on overdrive. A web fetch comes back unreadable and the
  agent asks whether the thing even exists. With no recency search it
  retrieves last year's answer. On SWE-Bench Pro, agent scores fall sharply
  as a task spans more files.
- Simple lookups are solved. The hard problems are the chains of dependency
  that experienced engineers hold in their heads, and that is where agents
  fail. Stanford's study of more than 100,000 developers found AI gains of
  30 to 40 percent on simple new code and 0 to 10 percent on complex work in
  existing codebases (conference talk, 2025, approximate figures). This talk
  is about getting agents there.

Lines the industry already accepts, for the talk's framing:

- "Context engineering" became a named discipline in mid-2025, from Tobi
  Lütke and Andrej Karpathy to Anthropic's own guide.
- Gartner predicts 60 percent of AI projects without AI-ready data will be
  abandoned through 2026.
- In Stack Overflow's 2025 survey, 46 percent of developers distrust AI
  accuracy, and "almost right, but not quite" answers top the frustrations.

## 1. Context, defined

- The model answers from its training plus whatever is in its prompt. That
  second part is the context.
- The analogy: briefing a capable new colleague before a meeting. Their
  results depend on the briefing.
- An agent works in many turns, so the briefing has to be rebuilt every turn.

## 2. Why today's approach falls short

1. **Search finds look-alikes.** Vector search returns text that sounds like
   the question. The fact that links the answer to the question often sounds
   like neither. Example: "Which customers are affected by the library we
   deprecated?" needs the fact "service Y uses library X", which mentions
   neither customers nor deprecation.
2. **The agent decides whether to look, and often does not, or looks
   wrong.** Given a graph as an optional tool, agents never called it in 51
   of 88 trials (CodeCompass, arXiv 2602.20048). In a December test of 20
   runs per arm, a memory search tool alone got 0 of 20 right: the agent
   called it 18 times and searched the wrong term. One cue line in the
   prompt got 20 of 20 (community report, 2026-12).
3. **Facts change.** On MemoryAgentBench's multi-hop fact-update task, no
   method tested scored above 28 percent, and graph memory products did no
   better than keyword search (arXiv 2507.05257 v4).

## 3. The idea: an engine reasons about context

- The engine runs before every turn. It works out what the question is
  about, decides which stores to ask, gathers what is needed, keeps it
  within a size budget, and hands the model the briefing.
- Looking is not the agent's choice. The engine always runs; it chooses the
  briefing's contents.
- Evidence: the one large gain on fact updates came from changing assembly,
  separating "find the evidence" from "answer the question", which raised
  multi-hop accuracy to 41 percent with gpt-4o (Reddy and Challaram, arXiv
  2606.01435).
- The other side, stated fairly: a December post, "The bitter lesson for
  agent memory", found strong models searching raw logs with SQL and
  full-text matched or beat purpose-built memory systems, and favors letting
  the agent call tools. The engine keeps an optional tool for questions its
  rules do not cover.

## 4. The four parts, in plain words

| Part | Plain word | What it does |
|---|---|---|
| Ontology | The dictionary | Names the kinds of things and how they relate (customer, service, library; "runs", "depends on"), so everything is filed the same way and the engine knows what a question is about |
| Dependency graph | The map | Holds the connections as named links, so the engine can follow a chain |
| Other stores | The filing cabinets | Search for text, tables for numbers, long context for small sets; each used for the questions it answers best |
| Working memory | The notepad | A small, focused copy of what this one agent needs for this one task |

Evidence for the dictionary:

- Plain definitions of business terms added 15 to 20 points by themselves
  (BIRD).
- OG-RAG (EMNLP 2025), the strongest peer-reviewed comparison found:
  ontology-grounded retrieval recovered 0.84 and 0.95 of the needed context
  on two datasets, against 0.41 and 0.78 for Microsoft GraphRAG, a graph
  built without a schema, and 0.22 and 0.14 for vector search.
- The limit: a schema too narrow drops relations the questions need. The
  dictionary has to cover every topic people raise.

## 5. One question, end to end

Walk "Which customers are affected by the library we deprecated?" through
the engine:

1. The dictionary says "library", "service" and "customer" are known kinds,
   joined by "depends on" and "runs". This is a chain question.
2. Because it is a chain question, the engine asks the map. The map follows
   library, to the services that depend on it, to the customers who run them.
3. A filing cabinet supplies the deprecation notice text.
4. The engine trims it to the budget and hands the model a short briefing:
   the customers, the path that links them, and the notice.
5. The model answers from that. It never had to decide to search.

## 6. The right store for the job

No store wins every question, so the engine routes. What each store does
with a chain of relationships, as verified on 2026-12-19:

| Store | Chains of relationships | Best at |
|---|---|---|
| Graph | Named links and a traversal built in; one query walks the chain | Impact, dependency, lineage, comparisons, order in time |
| Vector search | Degrades fastest as hops grow; repeated search closes much of the gap at 10 to 30 times the cost per question (IRCoT against HippoRAG) | Text that means the same thing in other words |
| Elasticsearch | Cannot walk a chain; flatten it into documents or run one query per hop | Keyword and full-text search, single facts, questions with no answer |
| OpenSearch | An experimental traversal command since 3.6, one search per level, at most 100 starting documents | The same as Elasticsearch |
| SQL | Can, with hand-written recursive queries; the SQL/PGQ graph standard ships only in part (bounded depth in Oracle, a research extension in DuckDB, reverted from PostgreSQL 19) | Defined business numbers, aggregates |

What the talk claims, and what it does not:

- It claims: relationships have to be stored as named connections, with a
  way to walk them of any length that handles loops safely. A graph has
  that built in; most other stores need workarounds.
- It claims: every retriever gets worse as hops grow, single-shot vector
  search worst. Graph methods lose less ground, and they pay once at
  indexing where repeated search pays on every question.
- It does not claim "nothing else works at 3+ hops": a vector agent loop
  tied GraphRAG at 3+ hops in the traceability study (arXiv 2608.00705), and
  model-guided flat search matched a graph on HoVer (83.5 against 84.0
  percent).
- It does not claim "the advantage grows with every hop": per-hop tables
  disagree (Quest-GNN, T²RAG, MemHop).
- It does not claim "SQL cannot do multi-hop": text-to-SQL scored 70 and 100
  percent on dbt's many-hop questions, where dbt's semantic layer scored 0.

The scaling argument, stated so it holds: as work gets more connected, the
cost of answering chain questions any other way grows with every question,
and the graph's cost does not.

## 7. Many agents: each gets a notepad

- Shared memory lives in one central database.
- Each sub-agent gets its own notepad: a copy of just its part, its lane,
  pulled from the central database into a small store that runs inside the
  agent (Relate, open source, no server).
- The agent works on its notepad. When it finishes, its changes go back to
  the central database, or the notepad is thrown away if the run went wrong.
- Lanes do not overlap, so two agents never edit the same thing.
- This is the idea databases have used since 1981: work on a private copy,
  check, then publish or discard (optimistic concurrency control).
- A caution from December: single agents matched or beat multi-agent systems
  on the newest models (arXiv 2612.28759). The notepad pays for itself when
  work is split for isolation and scope, not by default.

## 8. Keeping memory honest

- New facts replace old ones without deleting them, so the history and the
  source stay.
- Every fact records which agent wrote it and when.
- Do not save what the agent repeated back from its own briefing. The author's
  first live run did exactly that and overwrote the originals with copies.

## 9. Moving to intermediate: build and measure

- Build: a hook that runs the engine before each prompt and one that saves
  facts after each turn (the author's prototype; extraction cost less than a
  tenth of a cent per turn). Query from the last few messages, not only the
  prompt, because "yes, do that" says nothing on its own.
- Measure: did the answer use the briefing, how many tokens did the briefing
  cost, how long did it take, and was it right on chain questions and fact
  updates.
- Experiments nobody has published, which this work can run:
  1. Dictionary and map, each with and without the other, on one dataset.
  2. Ontology-driven routing before the turn, against the agent choosing its
     own tools.
  3. Engine briefing plus an optional search tool, against each alone.
  4. A notepad per agent, against one briefing built from the same central
     query.

## The demo: modernizing a codebase too big to hold in your head

- Index a complex legacy codebase completely.
- Map its dependencies in the store that fits each kind: calls, imports and
  service links in the graph; tables, versions and owners in Postgres; docs
  and tickets in search.
- Give each modernization sub-agent its lane and let the context engine
  brief it before every turn with the chain its change touches.
- Show the same change twice: without the engine the agent misses a
  third-level dependent and breaks it; with the engine the briefing names it
  first.
- Measure dependents caught, tokens per briefing, cost and time.
- Basis: the Stanford developer study and Microsoft's account of its COBOL modernization agents for Bankdata,
  over 70 million lines: on call chains, "We managed to reach level 3, but
  not beyond" (Microsoft engineering blog, 2025-07-09). The demo goes past
  level 3. It also rests on the Stanford study of more than 100,000
  developers (Yegor Denisov-Blanch, AI Engineer World's Fair, 2025): AI gains
  of 0 to 10 percent on complex work in existing codebases, with COBOL named
  among the languages where complex tasks could lose ground. The demo targets
  that gap.

## 10. Limits

- The dictionary has to be written and kept current.
- If the engine misreads the question, it hands over the wrong briefing
  every turn.
- Routing alone has shown small gains: MemRx at most 2.05 F1, and Han et
  al. found combining both kinds of evidence beat routing between them. The
  engine may need to combine stores, not only pick one.
- A memory read on every turn is easier to poison, so what gets saved needs
  checking.
- Each step adds time to every turn.

## Where this sits

The market is heading the same way:

- **Neo4j Context Engine**, private preview since 2026-10-20: a business
  ontology stored as a graph, an embedded Neo4j database, GraphRAG and MCP.
- **AWS Context**, generally available 2026-12-01: a managed service that
  builds a graph of business terms, rules, tables and documents in Neptune
  Analytics, with ontology import in preview. The agent calls it over MCP,
  and an AWS-run agent inside it chooses between graph, documents and SQL.
- **Microsoft Fabric IQ**'s data agent picks among up to five sources,
  ontology included. Snowflake Cortex Agents, Databricks' Supervisor Agent,
  Zep and Glean also put a layer between the data and the model.

Choosing a store per question already exists (Adaptive-RAG, LlamaIndex
routers, RouteRAG, MemRx in December). In every case found, the choice
happens inside the agent loop or a trained policy, or the agent must call
the service first.

What this work adds is the combination, which no source read has:

1. The harness routes before every turn, so looking is
   never the agent's decision.
2. The ontology is the input that decides the route.
3. Each sub-agent works in its own scoped notepad pulled from shared memory,
   and only checked facts, signed by the agent, go back.
