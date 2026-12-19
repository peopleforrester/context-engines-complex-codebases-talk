---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: December 2026 results on context engineering and agent memory, and the prior art for routing retrieval by question. -->
<!-- ABOUTME: Research for `design-outline.md`; sources read 2026-12-19, papers mostly from abstracts as the note says. -->

# Part 6: December 2026 results and prior art for routing context across stores


Read 2026-12-19. Labels: [PR] peer-reviewed or accepted at a named venue, [PP] preprint,
[V] vendor claim, [OD] official docs, [CR] community report, [R] my reasoning, [L] local
corpus note. For arXiv items, "abstract" means only the abstract was read (through the
arXiv API, `export.arxiv.org/api/query?id_list=...`), not the full paper; numbers are the
authors' own. Publication date for arXiv is the v1 submission date from the API. Keys
(D1, P1 ...) point into Sources.

Already covered by the two earlier notes and not repeated here: CodeCompass, Han et al.
(RAG vs GraphRAG, including "Integration generally achieves higher performance than
Selection"), GraphRAG-Bench, Merge Without Measure (arXiv 2612.15556, a December paper
already in `graph-use-cases-and-landscape.md`), Glean's Waldo planner,
Zep's per-turn context block, Fabric IQ's "Use Graph when" line, and Neo4j Context Engine
as of 2026-12-06.

## Summary

- December added no paper or product that does what the thesis describes end to end.
  It added several pieces of it, and two results that cut against parts of it.
- **Closest December prior art for "reason about which store before answering":**
  MemRx (arXiv 2612.10320, D10) routes each query to one of several memory views
  (raw, consolidated, relational) using a retrieval probe, then answers with a single
  LLM call; gain is up to 2.05 F1 over the best fixed view. CHIEF (2612.20006, D11) is a
  router-assisted agent across PostgreSQL and Elasticsearch. Microsoft's Fabric data agent
  docs, updated 2026-12-11, say the agent "determines the most relevant data source
  (Lakehouse, Warehouse, Power BI dataset, KQL databases, ontology, or Microsoft Graph)"
  per question (P8).
- **December results that support the thesis:** a 120-run experiment in which a memory
  search tool produced 0/20 compliance and one prompt line produced 20/20 (D25, [CR]);
  ontology-bound agents beating multi-agent baselines on industrial asset tasks (D14);
  role-owned, scoped multi-agent memory beating shared designs (D15); Zep's argument that
  per-agent policies should decide "what facts and context graphs it can retrieve" (D21).
- **December results that cut against it:** "The bitter lesson for agent memory" (D24,
  [CR], 721 HN points) reports an agent querying its raw event log with SQL and full-text
  search matching or beating specialized memory, and favors closed-loop (tool) retrieval
  over pre-turn injection for strong models. A controlled study finds single-agent systems
  match or beat multi-agent ones on the newest models (D18). A fact-checking study finds
  model-guided flat search nominates complete 3-to-4-page evidence about as often as a
  graph (83.5% vs 84.0%) on HoVer (D17), which weakens "graph wins at 3+ hops" as a
  blanket claim.
- **What is genuinely not found [R]:** routing owned by the harness on every turn, whose
  input is the ontology (the question's entities and relation path typed against it)
  rather than tool descriptions or a trained classifier, choosing between a graph and a
  simple store, and whose output is a scoped working copy per sub-agent. Every element
  exists somewhere; the combination was not found in any source read.

## December 2026 results

### Papers (arXiv, 2026-12-01 to 2026-12-17; the API returned nothing later)

Routing and store selection

- **MemRx, "Different Strokes for Different Folks: Memory Transformation Routing for LLM
  Agents"**, 2026-12-07, [PP], abstract (D10). Claims no single memory transformation
  dominates: "each improves some queries while degrading others". MemRx "selects among raw
  and transformed memory views for each query", using "Probe-Conditioned Routing" that
  combines the query with "memory-state signals extracted from a lightweight retrieval
  probe", because "the query does not reveal how relevant evidence is organized in memory".
  Gains "up to 2.05 average F1 points over the strongest fixed transformation on LoCoMo".
  **Supports** per-question selection of a memory representation, and is prior art for it.
  The views are transformations of one history, not separate stores, and the router is
  trained, not ontology-driven [R]. The small gain matches Han et al.'s finding that
  selection helps less than integration [R].
- **CHIEF**, 2026-12-12, [PP], abstract (D11). "A router-assisted, execution-in-the-loop
  agent that integrates PostgreSQL, Elasticsearch, and a local join service" over clinical
  tables and notes; new six-route benchmark MIMIC-XQ (7,883 questions). 0.984 execution
  accuracy on 5,004 scalar questions vs 0.954 for single-query generation; 0.781 vs 0.575
  on 1,778 compositional questions; "75 times fewer LLM tokens than BlendSQL". Ablation:
  "the main gain comes from multi-step execution with backend feedback, whereas explicit
  operator hints have only a small effect". **Neutral to mixed:** cross-store routing
  exists and works; the gain is credited to execution feedback, not to the routing step.
- **MemDirector**, 2026-12-17, [PP], abstract (D12). A "learnable policy router" picks, per
  instance, a skill specifying "writing preference, conflict policy, topic policy,
  retrieval mode, fusion policy, and answer policy"; trained with GRPO. MemoryAgentBench
  macro 0.450, "17.5 percentage points above the strongest reproduced system-level
  baseline". **Supports** per-question policy selection, including retrieval mode; trained
  router, single store [R].
- **ALEX**, 2026-12-09 (v2 2026-12-15), accepted AAAI 2027 Main Track per the comment,
  [PR as stated], abstract (D13). A complexity classifier assigns questions "to three
  complexity levels" and "directs queries to specialized reasoning workflows"; +8.95 and
  +5.49 points accuracy on two legal RAG benchmarks. **Neutral:** Adaptive-RAG-style
  complexity routing applied to law; one store.
- **LIRAS**, 2026-12-14, [PP], abstract (D26). Builds "a structured representation" of
  each legal query's intents, issues "one focused query per intent", then agentic
  post-selection; "the gains arise primarily from the harness rather than from
  unstructured model judgment". **Supports** harness-owned structure before retrieval.

Graph versus flat retrieval

- **"When Does Structure Earn Its Cost? Graph Paths, Model-Guided Flat Search and the
  Judge in Multi-Hop Fact-Checking"**, 2026-12-14, [PP], abstract (D17). On fictional
  worlds, reserving the best graph path "raises complete multi-hop evidence recovery from
  14.6% to 88.5%", falling to 57.3% when relation cues are rewritten. On 400 HoVer claims
  needing three or four pages, "a name graph without alias resolution and model-guided flat
  search nominate complete evidence for 84.0% and 83.5% of claims". With MiniLM selection,
  reservation lifts the graph from 40.5% to 49.2% and guided flat search from 40.2% to
  72.2%. **Contradicts** a blanket "graph wins at 3+ hops"; supports "graph wins when
  relations are explicit and the reader cannot be trusted to find the bridge" [R].
- **ROPE**, 2026-12-09, accepted AAAI 2027 per comment, [PR as stated], abstract (D16).
  Relation-driven multi-hop KG-RAG; "4.7% higher average accuracy than the strongest
  baseline" on HotpotQA, 2WikiMultihopQA and MuSiQue. **Supports** graph structure for
  multi-hop.
- **CompassRAG**, 2026-12-09, [PP], abstract (D27). Multi-turn GraphRAG with a "Dynamic
  Evidence Graph" as working memory across turns; "consistently outperforms existing
  baselines" (no numbers in abstract). **Supports**, weakly.
- **Noesis**, 2026-12-08, [PP] with patent applications named in the comment, so treat as
  close to [V], abstract (D28). "A production deterministic-first retrieval system";
  claims "Current RAG and GraphRAG systems still produce confabulated values at rates
  exceeding 10%"; 85.15% on a 1,000-question multi-hop benchmark with a local 35B model;
  "zero of 4,000 answers are classified ungrounded". **Supports** deterministic-first
  retrieval; single deployment, self-evaluated.

Ontology-grounded retrieval and agents

- **"Ontology-Driven Agents for Industrial Asset Operations"**, 2026-12-11, [PP],
  abstract (D14). An ontology (ISTO) linking typed assets, failure relations and
  telemetry, queried "through asset- and time-scoped domain skills"; "introducing ISTO
  enables even a single agent to outperform multi-agent baselines over flat tool
  interfaces"; 98.72% data retrieval pass rate and 93.59% answer correctness on IBM
  AssetOpsBench read-only scenarios. **Supports** the ontology role and scoped access;
  the scoping is by asset and time inside "isolated workspaces (enclosures)", which is the
  nearest December analogue to a scoped working copy [R].
- **Ontology-RAG**, 2026-12-03 (v2 2026-12-14), [PP], abstract (D29). Zero-LLM-index
  ontology over documents; Light Mode 87.32% macro Recall@5 on MuSiQue, 2Wiki and HotpotQA
  with "zero query LLM calls"; 82.66% Hits@4 on MultiHop-RAG vs 80.71% for ontology-free
  hybrid plus rerank. **Supports** ontology-structured multi-hop retrieval.
- **Knowledge-Context Protocol for Chemistry**, 2026-12-10, [PP], abstract per arXiv page
  (D30). Packages "an ontology as a callable cartridge" with search, query and reasoning
  tools; improves QA on 440 chemistry questions across nine models. **Neutral:** the
  ontology is exposed as a tool, not used to route.
- **Four-Layer Neurosymbolic Hyperontology**, 2026-12-10, [PP], abstract (D31). Local RAG
  on PubMedQA, about 94% faithfulness vs about 82% for BM25. Single-author style system;
  **weak support**.
- **post-graph-rag, "Living, Governed Agent Memory in PostgreSQL"**, 2026-12-08, [PP],
  abstract (D32). Graph memory with "self-auditing ontologies" inside one PostgreSQL
  database; 97.44% on the 78 LongMemEval knowledge-update instances; a "destructive-overwrite
  cliff on historical/comparative queries (100.0 percent to 28.6 percent, McNemar p =
  0.0020)". **Mixed:** supports ontology and supersession; shows graph-shaped memory need
  not be a separate graph store [R].

Agent memory and context management

- **"Losing Track of Sources"**, 2026-12-17, accepted ACM SAC 2027 per comment, [PR as
  stated], abstract (D33). On 40 revocation cases: "Graphiti leaks a revoked claim through
  shared summaries, Mem0 loses claims that other sources still state, and Cognee exhibits
  neither error". Cause: systems "retain only which source wrote each item, not which
  sources support each claim". **Caveat for the thesis:** a central graph with summaries
  needs per-claim support sets or revocation leaks into every scoped copy [R].
- **LongMemOS**, 2026-12-03, [PP], abstract (D34). Deterministic, "zero-LLM,
  zero-learned-embedding write path" with "an embedded lightweight graph index" and
  "explicit supersedes chains"; self-reported 95.40% LongMemEval-S, 92.86% LoCoMo cat 1 to
  4, but 10.00% on MemoryAgentBench "CR-MH" (multi-hop conflict resolution). **Supports**
  deterministic assembly; its own multi-hop number is the weak spot [R].
- **Equip, Don't Replace (REMMI)**, 2026-12-06, accepted NeurIPS 2026 PALM workshop per
  comment, [PR as stated, workshop], abstract (D35). "LLM agents that replace it [the
  retriever] fail at search itself"; proposes a placement principle: "retrieval pipelines
  are suited to finding single pieces of evidence, agents to composing many, and tool use
  connects the two". Multi-evidence QS 32.8 to 49.8 (n=31, three runs). **Supports** a
  hybrid: engine-side retrieval for evidence, agent for composition.
- **Endless-Harness**, 2026-12-14, [PP], abstract (D36). A long-lived context-manager
  subagent records findings and summarizes; mean relative gains 11.6% (context manager),
  8.9% (skills), 11.8% (both) over the base DeepSeek harness. **Supports** harness-owned
  context management; it is a subagent, not a pre-turn engine [R].
- **Self-Context**, 2026-12-01, [PP], abstract (D37). Lets "the LLM ... take over context
  management" with an editable working graph and fold/unfold of history. **Neutral to
  contrary:** model-owned, not harness-owned.
- **HarnessKG**, 2026-12-11, accepted AAAI-27 per comment, [PR as stated], abstract (D38).
  Evolves "external memory, structured as a knowledge hypergraph", selecting changes "only
  when there is empirical evidence that the change improves performance"; transfers to a
  second frozen model. 57 points on HN (D39). **Supports** a structured, inspectable
  memory owned by the harness.
- **RACE**, 2026-12-02, [PP], abstract (D40). Rule-level evolution of an agent playbook to
  avoid append-only context growth. **Neutral.**
- **Threshold-able Hybrid Search on Metadata and Text**, 2026-12-04, [PP], abstract (D41).
  Retrieval that "abstains from retrieval" below a similarity threshold, "which avoids
  passing insufficiently relevant information to the agent". **Supports** an engine that
  can decide to inject nothing.
- **Plasmod**, 2026-12-04, cs.DB, [PP], abstract (D42). "An agent-native database" whose
  queries "return evidence with version, relation, provenance, and policy context",
  arguing that splitting these across "relational databases, vector databases, and hybrid
  storage systems" leaves coordination to the application. **Contradicts** the
  multi-store premise: one store with derived indexes instead of routing [R].

Multi-agent shared memory

- **RoMem, Role-Owned Memory**, 2026-12-10, accepted AAAI 2027 per comment, [PR as
  stated], abstract (D15). "Owner-specific raw memory pools"; "complete raw records remain
  directly accessible only to their owners, while graph-hop retrieval exposes controlled
  graph views and scoped insights"; 67.94 average, +5.69 over the strongest baseline, best
  in eight of nine framework-task settings. **Supports** scoped per-agent memory with graph
  views; it is not a working copy pulled from a central store [R].
- **"What Do Additional Agents Buy?"**, 2026-12-17, [PP], abstract (D18). With Sonnet 5 and
  Gemini 3.8 Flash, "SAS match or beat every MAS across our benchmarks, usually at lower
  cost (up to three times cheaper)"; MAS wins only on older backbones "where fresh subagent
  contexts counteract early stopping or accuracy plateaus on long trajectories". **Cuts
  against** the premise that per-sub-agent context is generally needed; per-sub-agent
  copies matter only where sub-agents are used for other reasons (scope, permissions,
  parallelism) [R].

### Vendor launches and engineering posts

- **Zep, "Why company brains outgrow markdown files"**, 2026-12-02, Patrick Kemp, [V]
  (D21). "Policies set for each agent decide what facts and context graphs it can
  retrieve"; "Markdown files and search indexes hand agents documents instead of facts."
  Cites Uber's agent answering in 38 seconds with a context graph vs 20 minutes and wrong
  without (Zep's secondhand report). **Supports** per-agent scoped context from a central
  graph.
- **Zep, "Build a context graph from your data with Setup Agent"**, 2026-12-08, [V] (D22,
  from the blog index; post not opened) and **"How to build a context graph from all your
  data with Zep"**, 2026-12-10, Patrick Kemp, [V] (D23). Tables, messages and documents
  load into one graph; "Setup Agent designs the entity types, the edge types and the custom
  instructions for the graph"; the agent calls `graph.get_context` and gets "the connected
  facts in one call". No routing between stores is described. **Contradicts** the
  multi-store premise by unifying into one graph; **supports** an ontology designed from
  the agent's job [R].
- **Zep, Graphiti 1.0**, 2026-12-17, [V], title and summary from the blog index only (D20).
- **Zep, Smart Query**, 2026-11-24 (just before the window), Preston Rasmussen, [V] (D19).
  "Plans each retrieval from what the previous retrievals returned", up to three rounds in
  Fast mode. The page "does not say how Smart Query classifies a question". Prior art for
  engine-side multi-hop planning inside one store.
- **Neo4j press release "Neo4j Showcases AI Momentum"**, 2026-12-09, [V] (D6). Context
  Engine "Helps organizations accelerate the creation of a shared knowledge layer across
  enterprise systems"; a Neo4j-sponsored NICD study found agents using GraphRAG
  "approximately 80% more truthful" than vector-only (study not opened). No Context Engine
  release in December (D7). Product page still reads "AVAILABLE NOW IN Private PREVIEW" and
  does not say whether context is pushed before a turn or pulled as a tool (D8).
- **Neo4j blog, "Why there's a disconnect between AI and real-world context"**, 2026-11-30,
  Enzo Htet, [V] (D9). Vector search "scores each chunk on its own"; GraphRAG "starts with
  semantic search to find an entry point"; no routing between stores; cites an IDC figure
  of 44% fewer hallucinations (not opened).
- **Microsoft Fabric data agent docs**, updated 2026-12-11, [OD] (P8). See Routing prior
  art; the update date falls in the window.
- **Databricks Agent Bricks Supervisor Agent docs**, last updated 2026-12-11, [OD] (P9).
  See Routing prior art.
- **AWS Context**, GA 2026-12-01, [V] (D5): "AWS Context is generally available, with free
  context graph creation and storage"; ontologies in preview; "Instead of searching various
  isolated sources, agents query the graph." Unifies rather than routes [R]. Another agent
  covers AWS.

### Community reports

- **"The bitter lesson for agent memory"**, Arjun Kumar, Hatchery, 2026-12-02, [CR, authors'
  own setup] (D24); HN 721 points on 2026-12-06 (D39). "Allowing an agent to run SQL
  queries and search over its own event log beats or matches specialised memory systems";
  "memory systems lose valuable task-relevant information during compression"; "Wikis act
  as a scaffold for weaker models". DolphinBench: raw logs 85.7% at $4.73 vs Graphon 84.0%
  at $11.84 vs Mem0 70.7% at $96.21. It distinguishes open-loop (harness injects top-k
  before the turn) from closed-loop (agent queries by tool) and favors closed-loop, while
  conceding latency-sensitive applications favor injection. **Contradicts** pre-turn
  injection and up-front structure for strong models. A reply, "Search is not learning"
  (ampup.ai, HN 2026-12-15), was listed but not opened.
- **"Agent memory experiment: 0/20 with a search tool, 20/20 after one prompt line"**,
  hitl-systems on GitHub, run date 2026-12-04, [CR] (D25). Claude Sonnet 5.5 in Claude Code
  2.1.336, 20 runs per arm: no memory 0/20; decision in the prompt 20/20; keyword
  `search_memory` MCP tool 0/20 (18 of 20 runs called it, all searching "export", "No
  matching records"); tool plus one cue line 20/20. **Supports** the thesis directly: the
  agent called the tool but wrote the wrong query, so a harness that builds the query from
  the task's entities, or injects the decision, would have reached it [R]. Small, single
  task; the README's "0 of 23" does not match its own table (43).
- **recall-eval**, Hugging Face blog, David Corvoysier, 2026-12-09, [CR/V, authors' tool
  tuned on the set] (D43). On coding-agent transcripts "BM25's top 30 misses the answer for
  19% to 33% of questions". **Neutral:** retrieval quality, not routing.
- **OpenRouter, "RAG vs. MCP"**, 2026-12-03, [V] (D44). "Use MCP tools when your data is
  structured or sits behind an API"; "Use RAG for unstructured text"; it does not describe
  a router. **Supports** right tool for the job as practitioner guidance.
- **Max De Marzi, "Knowledge Graphs, Context Graphs and Logic Graphs"**, 2026-12-04, [CR]
  (D45). A "logic graph" of learned policies supersedes the context graph; no store
  routing or ontology. **Neutral.**
- **MotherDuck, "Context, Semantics, and what the Heck is an Ontology?"**, page undated;
  HN posting 2026-12-02, [V] (D46). Cites an agent skill that makes "the semantic layer the
  default for data questions" with raw SQL as fallback; "doesn't claim agents route queries
  based on an ontology". **Supports** a fixed preference order between stores as current
  practice.

### Searched, nothing December-dated found

Searched 2026-12-19: web searches for Anthropic, OpenAI, Google, LangChain, LlamaIndex,
Letta, Mem0, Glean, Databricks and Snowflake posts on context, memory or retrieval in
December 2026; the summaries named nothing December-dated from these vendors except
Glean's blog index (2026-12-03 Grok 4.7 availability, and an untitled 2026-12-15 agent
orchestration entry, neither opened). These were search-engine summaries, so this is "not
found by these searches", not "not published". Google Scholar was not searched; arXiv was
searched through its API with `submittedDate` filters for: "context engineering", "agent
memory", graphrag, ontology plus retrieval, router plus retrieval, routing plus RAG,
multi-agent plus memory, "knowledge graph" plus "multi-hop", "adaptive retrieval",
"query routing", subagent, "hybrid retrieval", "context management" plus agent,
"source selection", "context graph". The API returned no papers dated after 2026-12-17.

## Routing prior art

What exists, by who decides, when, and on what input.

| System | Date | Decides | When | Input to the decision | Stores chosen among | Label |
|---|---|---|---|---|---|---|
| Self-RAG | 2023-10-17 | The trained LM, via reflection tokens | During generation | Its own generation | Retrieve or not, one corpus | [PP] P1 |
| Adaptive-RAG | 2024-03-21, NAACL 2024 | "a smaller LM trained to predict the complexity level of incoming queries" | Before answering, per query | Query complexity | No retrieval, single-step, multi-step; one corpus | [PR] P2 |
| HybGRAG | 2024-12-20, ACL 2025 | Agentic loop with "a retriever bank and a critic module" | Iteratively | Critic feedback | Textual and relational retrievers over one semi-structured KB | [PR] P3 |
| MoR | 2025-02-27 | "Planning-Reasoning-Organizing"; planning graph | Before retrieval | Query logic | Structural traversal and text matching | [PP] P4 |
| RouteRAG | 2025-12-10, ACL 2026 Findings per search summary | One RL-trained policy decides "when to reason, what to retrieve from either texts or graphs, and when to produce final answers" | Every reasoning step | Learned | Text vs graph | [PP] P5 |
| LlamaIndex RouterQueryEngine | undated docs | "LLM selectors" or "Pydantic selectors" | Per query | Tool descriptions, e.g. "Useful for summarization questions" | Any query engines (vector, summary, keyword, SQL) | [OD] P6 |
| LangChain Adaptive RAG cookbook | undated | `RouteQuery` with `datasource: Literal["vectorstore", "websearch"]` | Per question, before retrieval | Topic of the index described in the router prompt | Vector store vs web | [OD] P7 |
| neo4j-graphrag ToolsRetriever | undated docs | An LLM "to determine which tools from a provided set would be most helpful"; "can select multiple tools if necessary or none" | Per question | Tool descriptions, optional `system_instruction` | Any retrievers, e.g. vector and Text2Cypher | [OD] P10 |
| Microsoft Fabric data agent | docs updated 2026-12-11 | Azure OpenAI Assistant: "evaluates the user's question against all available data sources" | Per question | Schemas the user may read, developer instructions ("direct questions about financial metrics to a Power BI semantic model ... log analysis to the KQL database") | Up to five of lakehouse, warehouse, semantic model, KQL, ontology, Microsoft Graph | [OD] P8 |
| Snowflake Cortex Agents | undated docs | Agent planning: "The agent parses the request and decides how to answer it" | Plan, use tools, reflect loop | Tool descriptions; the page "doesn't say that semantic views or semantic models determine routing" | Cortex Analyst (SQL over semantic views) vs Cortex Search | [OD] P11 |
| Databricks Supervisor Agent | docs updated 2026-12-11 | Supervisor: "uses the information in the description to help it coordinate agents" | Per request | Subagent descriptions, user permissions, expert feedback used to "retrain and optimize the supervisor" | Genie spaces, knowledge assistants, other agents | [OD] P9 |
| Glean | page updated 2026-06-04 | A separate model, Waldo, decides "what to search, where to search, and when to stop" | Before the answering model's turn | Learned planner | Enterprise search indexes | [V] (earlier note S16) |
| Microsoft Agent Framework context providers (Neo4j) | docs updated 2026-11-17 | Fixed provider configured by the developer | Before each run: "recalls relevant memory before each run and persists new memory after it" | The conversation | One Neo4j index plus a Cypher `retrieval_query`; no choice among stores | [OD] P12 |
| MemRx | 2026-12-07 | Trained router with a retrieval probe | Before answering, per query | Query plus "memory-state signals" | Memory views of one history | [PP] D10 |
| CHIEF | 2026-12-12 | Router-assisted agent | Per question, with execution feedback | Question and backend results | PostgreSQL, Elasticsearch, join service | [PP] D11 |
| Semantic-layer NL2SQL agent (arXiv 2606.31041) | 2026-06-30, v2 2026-12-16 | Agent reasoning over a semantic layer; "routes execution across SQLite, BigQuery, and Snowflake backends" | Per question | Curated semantic layer; the abstract does not say it decides routing | Three SQL engines | [PP] P13 |
| Neo4j Context Engine | Oct 2026, private preview | Not stated publicly | Not stated | Six-layer ontology whose layers 3 to 5 are data products, physical systems, and tools and integration ("reach") | GraphRAG retrievers named; routing logic not described | [V] (P14) |

Answers to the specific questions

- **Adaptive-RAG** routes by query complexity before the answer, with a trained
  classifier, but across retrieval strategies on one corpus, not across stores (P2).
- **LlamaIndex routers** route per query across arbitrary engines, including SQL and
  vector, chosen by an LLM reading tool descriptions (P6). This is the generic form of
  "pick the store for the question" and has existed since at least 2023 [R; first-release
  date not verified here].
- **LangChain/LangGraph**: the adaptive RAG cookbook routes per question between a vector
  store and web search with a structured-output router (P7). LangGraph's agentic RAG
  tutorial has one retriever and leaves the retrieve-or-not decision to the model (P15).
- **Self-RAG** decides whether to retrieve, inside the trained model (P1); no store choice.
- **Glean** plans search with a separate model before the answering model's turn (earlier
  note S16). That is harness-owned, pre-turn, learned planning, which is the nearest
  production analogue to the author's "engine reasons before the turn", but over search
  indexes, without an ontology.
- **Hybrid text-to-SQL plus vector routers**: Snowflake Cortex Agents (P11), Fabric data
  agent (P8), Databricks Supervisor Agent (P9), CHIEF (D11). All route inside the agent
  loop by LLM judgment over descriptions or schemas.
- **Microsoft Fabric IQ**: the ontology is a data source the data agent may choose, and
  ontology "grounds agents in shared business language" (P8, P16). No Fabric page read
  says the ontology decides which source answers. The routing input is schemas plus
  developer instructions (P8).
- **Neo4j Context Engine**: the ontology maps "your organization, processes, data, and AI
  assets to the systems underneath" (P14). That is the closest public statement to "the
  ontology knows where each kind of data lives"; whether it routes per question, and
  whether it pushes or is pulled, is not on any public page read (P14).
- **Ontology used to drive routing**: not found. Searched arXiv for ontology with
  "query routing" (0 results), ontology with routing and retrieval (13 results, none
  routing across stores by ontology), and "semantic layer" with agent and route. The
  nearest items use an ontology to scope or ground retrieval (D14 ISTO's asset- and
  time-scoped skills; D29 Ontology-RAG; D30 KCP as a tool) or keep a semantic layer
  between intent and engine (P13).

## What is genuinely new

[R] throughout, built from the table above.

Already done, so not novel on its own:

1. Choosing a retrieval strategy or source per question before answering: Adaptive-RAG
   (2024), LlamaIndex routers, LangChain adaptive RAG, MemRx (December).
2. Choosing between graph and text retrieval: HybGRAG, MoR, RouteRAG, Han et al.'s
   Selection strategy.
3. Choosing among structured and unstructured stores in one product: Fabric data agent,
   Cortex Agents, Databricks Supervisor, CHIEF.
4. Harness-side injection before every run: Microsoft Agent Framework context providers,
   Zep's context block.
5. A separate planner model ahead of the answering model: Glean.
6. An ontology that maps meaning onto underlying systems: Neo4j Context Engine, Fabric IQ,
   AWS Context ontologies (preview), Zep's Setup Agent entity types.
7. Scoped per-agent context from a shared graph: Zep's per-agent policies (December),
   RoMem's owner pools and scoped graph views (December), ISTO's enclosures (December).

Not found in any source read, so plausibly new if stated narrowly:

- **The routing decision lives in the harness, every turn, and is made before the agent
  sees the turn.** Every cross-store router found (Fabric, Cortex, Databricks, LlamaIndex,
  ToolsRetriever, RouteRAG) runs inside the agent loop as tool selection by an LLM, or is
  a trained policy inside the model. The harness-side, per-turn systems (Agent Framework
  providers, Zep context block) inject from one fixed retriever and do not choose a store.
  Glean is pre-turn and harness-owned but plans over search indexes only.
- **The routing input is the ontology.** Found routers decide from tool descriptions,
  schemas, developer instructions, query complexity, a retrieval probe or a learned policy.
  None found types the question's entities and the relation path it implies against an
  ontology and picks the store from that (for example, a path of three or more typed
  relations goes to the graph, a single keyed attribute goes to the simple store).
- **The output is a scoped working copy per sub-agent.** Scoped access exists (Zep
  policies, RoMem, ISTO enclosures, Fabric's permission-scoped sources), but each scopes
  reads against the shared store at query time. A per-sub-agent copy, pulled from the
  central store by the ontology-typed route and handed to the sub-agent as its own store,
  was not found (the earlier landscape note reached the same conclusion for the copy half).

Honest limits on the claim:

- "A stage not yet seen" is true only of the combination. Saying "no one routes context by
  question type" is false (Adaptive-RAG, LlamaIndex, Fabric). The defensible phrasing is
  "pre-turn, harness-owned, ontology-driven store selection feeding scoped working copies".
- Routing alone may be worth little. Han et al. found Selection weaker than Integration,
  and MemRx's per-query view routing gained up to 2.05 F1. An engine that routes and also
  integrates (graph path plus chunk evidence) has better support than a pure router.
- Two December results point the other way: strong models querying raw logs by tool
  (D24) and single agents matching multi-agent systems (D18). The thesis needs a reason
  the engine still pays with strong models: latency (D24 concedes it), governance and
  entitlement scoping (D21), and query construction failures like D25's "export" search.
- "Graph retrieval wins at 3+ hops" needs a qualifier: D17 shows model-guided flat search
  nominating complete 3-to-4-page evidence as often as a graph on HoVer. The graph's
  advantage held where relations were explicit and the selector was weak.
- No benchmark found tests ontology-driven pre-turn routing against LLM tool-choice
  routing on the same tasks. That is the measurement that would make the claim a result.

## Sources

All read 2026-12-19. arXiv abstracts were read through the arXiv API unless a line says the
abs page was opened.

December 2026 papers

- D10 MemRx, 2612.10320, 2026-12-07: https://arxiv.org/abs/2612.10320 [PP]
- D11 CHIEF, 2612.20006, 2026-12-12: https://arxiv.org/abs/2612.20006 [PP]
- D12 MemDirector, 2612.29028, 2026-12-17: https://arxiv.org/abs/2612.29028 [PP]
- D13 ALEX, 2612.14550, 2026-12-09, v2 2026-12-15, AAAI 2027 per comment: https://arxiv.org/abs/2612.14550
- D14 Ontology-Driven Agents for Industrial Asset Operations, 2612.18004, 2026-12-11: https://arxiv.org/abs/2612.18004 [PP]
- D15 RoMem, 2612.17124, 2026-12-10, AAAI 2027 per comment: https://arxiv.org/abs/2612.17124
- D16 ROPE, 2612.15038, 2026-12-09, AAAI 2027 per comment: https://arxiv.org/abs/2612.15038
- D17 When Does Structure Earn Its Cost?, 2612.21944, 2026-12-14: https://arxiv.org/abs/2612.21944 [PP]
- D18 What Do Additional Agents Buy?, 2612.28759, 2026-12-17: https://arxiv.org/abs/2612.28759 [PP]
- D26 LIRAS, 2612.21490, 2026-12-14: https://arxiv.org/abs/2612.21490 [PP]
- D27 CompassRAG, 2612.14996, 2026-12-09: https://arxiv.org/abs/2612.14996 [PP]
- D28 Noesis, 2612.13449, 2026-12-08: https://arxiv.org/abs/2612.13449 [PP, patent applications named]
- D29 Ontology-RAG, 2612.05414, 2026-12-03, v2 2026-12-14: https://arxiv.org/abs/2612.05414 [PP]
- D30 Knowledge-Context Protocol for Chemistry, 2612.16751, 2026-12-10 (abs page opened): https://arxiv.org/abs/2612.16751 [PP]
- D31 Four-Layer Neurosymbolic Hyperontology, 2612.16054, 2026-12-10: https://arxiv.org/abs/2612.16054 [PP]
- D32 post-graph-rag, 2612.14093, 2026-12-08: https://arxiv.org/abs/2612.14093 [PP]
- D33 Losing Track of Sources, 2612.28144, 2026-12-17, ACM SAC 2027 per comment: https://arxiv.org/abs/2612.28144
- D34 LongMemOS, 2612.04831, 2026-12-03: https://arxiv.org/abs/2612.04831 [PP]
- D35 Equip, Don't Replace, 2612.09750, 2026-12-06, NeurIPS 2026 PALM workshop per comment: https://arxiv.org/abs/2612.09750
- D36 Endless-Harness, 2612.22220, 2026-12-14: https://arxiv.org/abs/2612.22220 [PP]
- D37 Self-Context, 2612.01681, 2026-12-01: https://arxiv.org/abs/2612.01681 [PP]
- D38 HarnessKG, 2612.19018, 2026-12-11, AAAI-27 per comment: https://arxiv.org/abs/2612.19018
- D40 RACE, 2612.03366, 2026-12-02: https://arxiv.org/abs/2612.03366 [PP]
- D41 Threshold-able Hybrid Search, 2612.08363, 2026-12-04: https://arxiv.org/abs/2612.08363 [PP]
- D42 Plasmod, 2612.07772, 2026-12-04: https://arxiv.org/abs/2612.07772 [PP]

December 2026 vendor and community

- D5 About Amazon, "AWS Context launches...", 2026-12-01: https://www.aboutamazon.com/news/aws/aws-context-launches-free-context-graph-creation [V]
- D6 Neo4j press release, "Neo4j Showcases AI Momentum", 2026-12-09: https://neo4j.com/press-releases/neo4j-showcases-ai-momentum/ [V]
- D7 Neo4j press release list: https://neo4j.com/press-releases/ [V]
- D8 Neo4j Context Engine product page: https://neo4j.com/product/context-engine/ [V]
- D9 Neo4j blog, Enzo Htet, 2026-11-30: https://neo4j.com/blog/agentic-ai/ai-real-world-context-disconnect/ [V]
- D19 Zep, Smart Query, 2026-11-24: https://www.getzep.com/blog/smart-query-api/ [V]
- D20 Zep blog index (Graphiti 1.0 2026-12-17; Setup Agent 2026-12-08; other dates): https://www.getzep.com/blog [V]
- D21 Zep, "Why company brains outgrow markdown files", 2026-12-02: https://www.getzep.com/blog/company-brains-outgrow-markdown/ [V]
- D22 Zep, Setup Agent, 2026-12-08 (not opened; index entry only): https://www.getzep.com/blog/context-graph-setup-agent/ [V]
- D23 Zep, "How to build a context graph from all your data", 2026-12-10: https://www.getzep.com/blog/context-graph-from-your-data/ [V]
- D24 Hatchery, "The bitter lesson for agent memory", Arjun Kumar, 2026-12-02: https://hatchery.build/blog/the-bitter-lesson-for-agent-memory [CR]
- D25 hitl-systems, agent-memory-experiment, run 2026-12-04: https://github.com/hitl-systems/agent-memory-experiment [CR]
- D39 Hacker News Algolia search API, stories 2026-12-01 to 2026-12-19 (HarnessKG 57 points, item 50906326; bitter lesson 721 points, item 50779419): https://hn.algolia.com/api/v1/search [CR]
- D43 Hugging Face, "Introducing recall-eval", 2026-12-09: https://huggingface.co/blog/recall-eval [CR]
- D44 OpenRouter, "RAG vs. MCP", 2026-12-03: https://openrouter.ai/blog/insights/rag-vs-mcp/ [V]
- D45 Max De Marzi, 2026-12-04: https://maxdemarzi.com/2026/12/04/knowledge-graphs-context-graphs-and-logic-graphs/ [CR]
- D46 MotherDuck, undated page, HN 2026-12-02: https://motherduck.com/blog/context-layer-vs-semantic-layer-ontology/ [V]

Routing prior art

- P1 Self-RAG, 2310.11511, 2023-10-17: https://arxiv.org/abs/2310.11511 [PP]
- P2 Adaptive-RAG, 2403.14403, 2024-03-21, NAACL 2024: https://arxiv.org/abs/2403.14403 [PR]
- P3 HybGRAG, 2412.16311, 2024-12-20, ACL 2025: https://arxiv.org/abs/2412.16311 [PR]
- P4 MoR, 2502.20317, 2025-02-27: https://arxiv.org/abs/2502.20317 [PP]
- P5 RouteRAG, 2512.09487, 2025-12-10; ACL 2026 Findings per search result listing https://aclanthology.org/2026.findings-acl.1502/ (not opened): https://arxiv.org/abs/2512.09487 [PP]
- P6 LlamaIndex routers, undated: https://developers.llamaindex.ai/python/framework/module_guides/querying/router/ [OD]
- P7 Mistral docs, LangChain Adaptive RAG cookbook, undated: https://docs.mistral.ai/cookbooks/third_party-langchain-adaptive_rag_mistral [OD]
- P8 Microsoft Learn, Fabric data agent, updated 2026-12-11: https://learn.microsoft.com/en-us/fabric/data-science/concept-data-agent [OD]
- P9 Databricks, Supervisor Agent, updated 2026-12-11: https://docs.databricks.com/aws/en/generative-ai/agent-bricks/multi-agent-supervisor [OD]
- P10 neo4j-graphrag user guide, ToolsRetriever, undated: https://neo4j.com/docs/neo4j-graphrag-python/current/user_guide_rag.html [OD]
- P11 Snowflake, Cortex Agents, undated: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents [OD]
- P12 Microsoft Learn, Agent Framework Neo4j context providers, updated 2026-11-17: https://learn.microsoft.com/agent-framework/integrations/neo4j-graphrag [OD]
- P13 Semantic-Layer-Mediated Agent, 2606.31041, 2026-06-30, v2 2026-12-16 (abs page opened): https://arxiv.org/abs/2606.31041 [PP]
- P14 Neo4j Context Engine product page (same as D8) [V]
- P15 LangChain docs, LangGraph agentic RAG, undated: https://docs.langchain.com/oss/python/langgraph/agentic-rag [OD]
- P16 Microsoft Learn, Fabric IQ overview, updated 2026-11-20: https://learn.microsoft.com/en-us/fabric/iq/overview [OD]

