---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Research for the context engine paper (`design-outline.md`), one of four parts. -->
<!-- ABOUTME: Every source was read 2026-12-19; each claim carries its evidence label. -->


# Part 4: Use cases where graph context wins, where it loses, and the landscape

Read 2026-12-19 unless a line says otherwise. Labels: **[peer-reviewed]**, **[preprint]**,
**[vendor]** (a seller's own claim or benchmark), **[official docs]**, **[press/analyst]**,
**[community]**, **[reasoning]** (this note's own inference, no source makes it).
"Working note" and "fact sheet" mean an unpublished note by the same author, with its own
read date wherever it differs.

## Verdict

Graph-based context wins decisively when the question is itself a path of unknown length
over typed relationships and the answer must be exact and explainable: dependency and
impact analysis, entitlement and delegation chains, provenance of the context itself, and
multi-hop or comparison questions over entities that were already linked in the source.
Independent benchmarks agree on that shape: graph retrieval wins multi-hop, comparison and
temporal-ordering questions and ties or loses on single-hop lookup, detail questions,
unanswerable questions and detail summarization (Han et al., KDD 2026; GraphRAG-Bench,
ICLR 2026; RAGSearch, 2026 preprint). No result read supports leading with
"temporal memory": on MemoryAgentBench's fact-supersession task the graph memory products
(Zep, Mem0, Cognee, GraphRAG) scored below BM25. The strongest results come from graphs
built deterministically from structured sources (code, manifests, ACLs, ticket fields),
and the strongest argument for a harness-side context engine is that agents given a graph
tool skipped it in 58% of trials, so the paper should narrow to "deterministic,
structurally built graph context, pushed by the harness, for relationship questions".

## Benchmarks, by question type

| Question type | Graph result | Key evidence |
|---|---|---|
| Single-hop factual | Loses or ties | Han NQ F1: RAG 64.78, GraphRAG local 63.01, global 54.48. GraphRAG-Bench fact retrieval: RAG+rerank 60.92 vs HippoRAG2 60.14, MS-GraphRAG 49.29 (Novel) |
| Multi-hop | Wins, margin shrinking with agentic search | Han MultiHop-RAG: HippoRAG2 70.27, local 69.01 vs RAG 67.02. RAGSearch single-shot: +27.23 multi-hop vs +0.47 general QA |
| Comparison | Wins | Han MultiHop-RAG comparison: RAG 57.59, global 64.02, local 60.63 |
| Temporal ordering (in documents) | Wins clearly | Han MultiHop-RAG temporal: RAG 30.70, local 50.60, global 53.34, HippoRAG2 49.91 |
| Temporal supersession (memory) | Loses as products ship today | MemoryAgentBench FactConsolidation: Zep 7/3, Mem0 18/2, GraphRAG 14/2, Cognee 28/3 vs BM25 48/3 (single-hop/multi-hop %) |
| Null / unanswerable | Loses | Han MultiHop-RAG null: RAG 96.01, local 80.07, global 19.27 |
| Inference (single doc reasoning) | Ties or loses | Han: RAG 92.16, HippoRAG2 91.54, local 86.89 |
| Summarization (detail, reference-scored) | Loses or ties | Han ROUGE-2: RAG and HippoRAG2 lead; community global weakest |
| Summarization (corpus-wide, diversity) | Wins on diversity only | Han: global favored for diversity under LLM judge, with order bias |
| Aggregation | Not measured in the sources read | See note below |

### Han et al., "RAG vs. GraphRAG: A Systematic Evaluation and Key Insights"

KDD 2026 per the paper's own front matter **[peer-reviewed]**
(https://arxiv.org/html/2502.11371v4, read 2026-12-19). Llama-3.1-8B unless stated.

- Single-hop NQ F1: RAG 64.78, Community-GraphRAG local 63.01, global 54.48, HippoRAG2
  61.03, KG-GraphRAG triplets only 34.28. The paper: "RAG excels on detailed single-hop
  queries."
- HotpotQA F1: HippoRAG2 63.01, local 61.66, RAG 60.04, global 45.16, KG triplets 25.02.
- MultiHop-RAG accuracy by query type (RAG / local / global / HippoRAG2): inference
  92.16 / 86.89 / 89.34 / 91.54; comparison 57.59 / 60.63 / 64.02 / 58.41; null
  96.01 / 80.07 / 19.27 / 85.71; temporal 30.70 / 50.60 / 53.34 / 49.91.
- Query-based summarization ROUGE-2: RAG, RAPTOR and HippoRAG2 "generally" perform well;
  community global is weakest (SQuALITY: RAG 10.08, global 6.99). Under an LLM judge global
  wins diversity, RAG wins comprehensiveness, and the paper warns that "reversing the order
  of presented summaries leads to substantially different, and in some cases opposite,
  judgments."
- Combining: "Integration generally achieves higher performance than Selection"; on
  MultiHop-RAG with Llama 3.1-70B, Selection and Integration improve the best baseline by
  1.1% and 6.4%.
- Takeaway for the paper **[reasoning]**: the variant matters more than "graph vs not".
  KG triplets alone lose badly everywhere; HippoRAG2 (passage graph with entity links) is
  the variant that rarely loses. Integration (graph evidence plus chunk evidence) beats
  routing, which argues for a context engine that assembles both.

### GraphRAG-Bench (Xiang et al., "When to use Graphs in RAG")

ICLR 2026 poster (https://www.iclr.cc/virtual/2026/poster/10007992, read 2026-12-19)
**[peer-reviewed]**; figures from https://arxiv.org/html/2506.05690v3 (read 2026-12-19),
GPT-4o-mini, accuracy.

- Novel: fact retrieval RAG+rerank 60.92 vs HippoRAG2 60.14, LightRAG 58.62, MS-GraphRAG
  49.29; complex reasoning RAG+rerank 42.93 vs HippoRAG2 53.38, MS-GraphRAG 50.93, LightRAG
  49.07.
- Medical: fact retrieval RAG+rerank 64.73 vs HippoRAG2 66.28, MS-GraphRAG 38.63; complex
  reasoning RAG+rerank 58.64 vs HippoRAG2 61.98, MS-GraphRAG 47.04.
- "basic RAG is comparable to or outperforms GraphRAG in simple fact retrieval tasks";
  "GraphRAG's advantages emerge clearly as questions grow more complex".
- Cost: average prompt tokens on Novel, vanilla RAG about 879, MS-GraphRAG global about
  331,375, HippoRAG2 about 1,008.

### RAGSearch: "Do We Still Need GraphRAG?" (Fan et al., arXiv 2604.09666)

**[preprint]** (https://arxiv.org/abs/2604.09666 and https://arxiv.org/html/2604.09666,
read 2026-12-19).

- Single-shot: GraphRAG gains "+0.47" on general QA (NQ, PopQA, TriviaQA) and "+27.23
  across HotpotQA, 2Wiki, and Musique".
- Agentic search: "agentic search substantially improves dense RAG and narrows the
  performance gap to GraphRAG"; the multi-hop gap "decreases from +27.23 (single-shot) to
  +26.59" under GraphSearch. GraphRAG is "more robust and stable than dense RAG in agentic
  search", and "dense RAG remains a practical and competitive choice for general QA due to
  its lower construction cost."
- Offline cost per 1M corpus tokens: GraphRAG 1.72 h and $13.19; HippoRAG2 1.19 h and
  $2.85; LinearRAG 0.68 h and $0. Retrieval context per query: GraphRAG 22,160 tokens,
  HippoRAG2 3,229.

### Requirements traceability by hop count (Akarsu et al., arXiv 2608.00705)

**[preprint]**, Turkish Aerospace and TU Munich (https://arxiv.org/html/2608.00705, read
2026-12-19). Its "GraphRAG" is a typed-edge local-walk retriever, not Microsoft's
community system. Citation F1, DO-178C corpus, local embedder, 1-hop / 2-hop / 3+-hop:

- Vanilla 0.757 / 0.712 / 0.089; GraphRAG 0.751 / 0.720 / 0.172; Agentic+Graph
  0.566 / 0.415 / 0.219 (3+-hop vs vanilla, Holm p < 10^-6).
- Vanilla and GraphRAG are statistically tied at 1 and 2 hops; the agentic loop costs
  0.19 to 0.30 F1 there. GraphRAG wins every MuSiQue stratum (3+-hop 0.463 vs 0.277).
- Faithfulness on DO-178C GraphRAG falls with hops (GPT-5.4 judge 0.74, 0.64, 0.40).
- The paper opens: "Reported verdicts on GraphRAG versus vector RAG disagree," and
  attributes part of that to scoring the retrieved set versus the answer's citations.

Read with care: the paper's vector-only agent loop ties GraphRAG at 3+ hops (0.175 against
0.172), no pipeline scores above 0.254, and the 3+-hop ordering is not significant under its
second embedder. See `vector-multi-hop-evidence.md` **[reasoning]**.

### MemoryAgentBench and the FactConsolidation task

- MemoryAgentBench is Hu, Wang and McAuley, arXiv 2507.05257 v4 (28 June 2026) **[preprint;
  no venue listed]** (https://arxiv.org/abs/2507.05257, read 2026-12-19). arXiv 2606.01435,
  which the brief names, is a different paper that cites it (see below).
- FactConsolidation, single-hop / multi-hop %, from https://arxiv.org/html/2507.05257v4
  (read 2026-12-19): GPT-5-mini long context 78 / 28; GPT-4o long context 60 / 5; BM25
  48 / 3; Text-Embed-3-Large 28 / 4; HippoRAG-v2 54 / 5; Cognee 28 / 3; Mem0 18 / 2;
  GraphRAG 14 / 2; Zep 7 / 3; MemGPT 28 / 3.
- Accurate retrieval average: HippoRAG-v2 65.1 vs Text-Embed-3-Large 54.6, while GraphRAG
  40.9, Zep 37.5, Mem0 32.6, Cognee 28.3. The paper groups Mem0, Cognee and Zep as
  "structure-augmented RAG" and concludes "all methods fail on the multi-hop situation (with
  achieving at most 28% accuracy)."
- arXiv 2606.01435 (Reddy and Challaram, "Reliable Post-Retrieval Assembly for Agent
  Memory", poster at the Lifelong Agent Workshop, COLM 2026) **[peer-reviewed workshop]**
  (https://arxiv.org/abs/2606.01435, read 2026-12-19): of the MemoryAgentBench v3 systems
  "the best reported retrieval/memory result is 54% single-hop" and "all 22 reported systems
  score at most 7% multi-hop". Its own pipeline, which separates evidence extraction from
  answer-policy execution, reaches 82% / 93% single-hop and 27% / 41% multi-hop with
  gpt-4o-mini / gpt-4o; most of the gain comes from that separation, "not from the freshness
  operator itself", and the claim is limited to current-value questions with explicit
  version metadata.
- Reading for the paper **[reasoning]**: supersession failed in the assembly step, not the
  store. That supports a context engine that assembles deterministically (resolve the
  current value, then hand it over), and does not support "a temporal graph fixes
  contradictions". The fact sheet's line that the 7% figure is "unsolved everywhere"
  (an unpublished working note claim 3) stays true; the stronger point is that
  Zep's temporal graph scored 7% single-hop in that harness.

### LongMemEval, by question type (Zep paper)

Zep, arXiv 2501.13956 **[vendor; preprint]** (https://arxiv.org/html/2501.13956v1, read
2026-12-19). Full context vs Zep, gpt-4o: single-session-preference 20.0 vs 56.7;
single-session-assistant 94.6 vs 80.4 (Zep worse, "a notable exception"); temporal-reasoning
45.1 vs 62.4; multi-session 44.3 vs 57.9; knowledge-update 78.2 vs 83.3; single-session-user
81.4 vs 92.9. With gpt-4o-mini, knowledge-update fell 76.9 to 74.4 and single-session-assistant
81.8 to 75.0. Overall (from an earlier working fact sheet, claim 5): 60.2% vs 71.2%, latency 28.9 s vs
2.58 s.

Merge Without Measure (Izgorodin and Timoshina, arXiv 2612.15556) **[preprint]**
(https://arxiv.org/abs/2612.15556 and https://arxiv.org/html/2612.15556, read 2026-12-19)
simulates two policies on LongMemEval's 78 knowledge-update questions, running no memory
system: "store both and rank the newer first" 78.2% vs invalidation-as-deletion 80.8%,
p=0.83, a tie by cancellation. Deletion wins the current-value stratum 11:0 and loses the
lookback stratum 1:10. It also notes that in Graphiti "a fact whose contradiction the model
misses survives unsurfaced". This is the best evidence found for keeping invalidated edges
with validity times (the lookback questions need history), and it is equally an argument
for any versioned store, not only a graph **[reasoning]**.

### LoCoMo and the Zep vs Mem0 dispute

- Mem0 paper, arXiv 2504.19413 **[vendor; preprint]** (https://arxiv.org/html/2504.19413v1,
  read 2026-12-19), J score by category, Mem0 / Mem0g (graph) / Zep: single-hop
  67.13 / 65.71 / 61.70; multi-hop 51.15 / 47.19 / 41.35; open-domain 72.93 / 75.71 / 76.60;
  temporal 55.51 / 58.13 / 49.31. Overall: full context 72.90, Mem0g 68.44, Mem0 66.88, Zep
  65.99, best RAG 60.97. The paper says graph memory "does not provide performance gains"
  on multi-hop and gives a "marginal performance drop" on single-hop. p95 latency: full
  context 17.117 s, Mem0g 2.590 s. Memory store: Mem0g about 14k tokens, Zep more than
  600k, raw conversation about 26k.
- The dispute, read at the primary: Mem0's CTO opened getzep/zep-papers#5 on 2025-05-08,
  "Revisiting Zep's 84% LoCoMo Claim: Corrected Evaluation & 58.44% Accuracy", citing
  inclusion of the adversarial category; Zep's Daniel Chalef replied 2025-05-12: "The
  corrected score is 75.14% +/- 0.17 (over 10 runs)" and "We stand by our critique of your
  methodology" (`gh issue view 5 --repo getzep/zep-papers`, read 2026-12-19) **[vendor, both
  sides]**. Zep's post (https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/,
  metadata 2025-05-06, read 2026-12-19) lists Mem0's implementation faults ("assigned the
  user role to both participants", sequential searches) and LoCoMo's ("lacks questions
  designed to test knowledge updates").
- LoCoMo itself: Penfield's audit found "99 score-corrupting errors in 1,540 questions
  (6.4%)", and the judge "accepted 62.81%" of intentionally wrong, topically adjacent answers
  (https://dev.to/penfieldlabs/we-audited-locomo-64-of-the-answer-key-is-wrong-and-the-judge-accepts-up-to-63-of-intentionally-33lg,
  read 2026-12-19; the URL's "64" is 6.4%) **[community]**.
- Use in the paper: cite the dispute as a reason to avoid LoCoMo, not any score from it.

### Aggregation

None of the benchmark papers read breaks out aggregation ("how many", "total") as a
question type; Han's MultiHop-RAG types are inference, comparison, temporal and null.
Searched: the five papers above and the GraphRAG-Bench task list. The nearest evidence is
an earlier working fact sheet's Braintrust result, SQL answering 100% at $0.51 vs bash 52.7% at
$3.34 on structured data (an unpublished working note claim 17, single published
eval). **[reasoning]**: aggregation is a query-engine question (SQL or Cypher over
structured data), not a graph-vs-vector one, and the paper should say so rather than claim it.

## Decisive use cases, ranked

Ranked by how clearly a structural reason and independent evidence line up.

### 1. Dependency and impact analysis (blast radius), including code graphs

- **Structural reason [reasoning]:** "what breaks if this changes" is a transitive walk of
  unknown depth across typed edges (calls, imports, deploys-to, reads-table). Similarity
  search returns similar text, not dependents.
- **Evidence.** Traceability curve above: tied at 1 to 2 hops, graph-aided pipelines
  lead at 3+ hops on one of two embedders (arXiv 2608.00705) **[preprint]**. CodeCompass: on hidden-dependency
  tasks, coverage of required files 99.4% with a Neo4j file graph vs 76.2% plain and 78.2%
  BM25; completion (full coverage) 66% vs 54% over all groups; on structural tasks the graph
  condition scored lower, 76.4% vs 79.7% (https://arxiv.org/abs/2602.20048v1, read
  2026-12-19; body figures from an unpublished working note, read by that note
  2026-11-21) **[preprint, single author]**. Codebase-Memory: graph-native queries such as
  "hub detection and caller ranking" match or beat a file explorer on 19 of 31 languages
  at about 10x fewer tokens, with overall answer quality 83% vs 92%
  (https://arxiv.org/abs/2603.27277) **[preprint]**.
- **Deployments.** GitLab Orbit, "a live, queryable graph of all your code, merge requests,
  pipelines, deployments, vulnerabilities, and ownership", served to Claude Code and others
  over MCP with a "Cypher-like DSL"; data lands "via change-data-capture into ClickHouse";
  GitLab claims up to 11x faster and 4.5x fewer tokens, and a customer test at about 70% vs
  58% accurate review comments against RAG (https://about.gitlab.com/blog/introducing-gitlab-orbit/,
  2026-06-10) **[vendor]**. Blitzy "uses a graph database from Neo4j" and its agents "run
  queries in Neo4j's Cypher language constantly" (SiliconANGLE, 2026-09-28,
  https://siliconangle.com/2026/09/28/knowledge-graphs-blitzy-coding-agents-codebase-context-neo4jgraphsummit/)
  **[press, quoting the vendor]**. Microsoft's Fabric IQ docs: "Use Graph when
  relationship-heavy questions (like impact chains, dependencies, and shortest paths) drive
  your decisions" (https://learn.microsoft.com/en-us/fabric/iq/overview, updated
  2026-11-20) **[official docs]**.
- **Counter-arguments.**
  - mcpbr: a code-graph MCP server lowered Claude Sonnet's SWE-bench Verified resolve rate
    from 49.8% to 42.4% and helped on 1 of 12 repos (https://zenodo.org/records/18627369,
    2026-02-12) **[preprint, not peer-reviewed]**.
  - Agents skip the tool: 51 of 88 CodeCompass trials with graph access (58%) never called
    it (same sources).
  - grep: Claude Code's team tried local vector databases and indexing, which had "stale
    indexes" and "permission complexity" drawbacks, and model-driven file search did better
    (Pragmatic Engineer's summary of the Boris Cherny interview, 2026-03-04,
    https://newsletter.pragmaticengineer.com/p/building-claude-code-with-boris-cherny; not a
    direct quote, no benchmark published) **[community]**. Anthropic's context-engineering
    post: Claude Code drops CLAUDE.md in "up front" and uses "glob and grep" just in time,
    and "the most effective agents might employ a hybrid strategy"
    (https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents,
    2025-09-29) **[vendor, official engineering blog]**.
  - Language servers already answer single-repo "who calls this" (claude-neo4j's rejection,
    in the findings note above) **[working note]**.
  - SQL: recursive CTEs answer fixed and variable depth in Postgres; Postgres 19 had
    SQL/PGQ (`GRAPH_TABLE`) committed and then reverted on REL_19_STABLE on 2026-09-07
    ("Revert SQL Property Graph Queries (SQL/PGQ)",
    https://www.postgresql.org/message-id/E1x3f62-00000003sxF-0zQO@gemulon.postgresql.org)
    **[official]**. GitLab Orbit itself is a graph model on ClickHouse, not a graph
    database. Whether Cypher beats SQLite recursive CTEs for these queries is unmeasured on
    the fleet (findings note, "The open measurement").
- **Verdict [reasoning]:** decisive when the walk crosses systems (repo to service to table
  to owner) and depth is unknown; within one repo, LSP and grep are strong incumbents. The
  "graph model" is decisive; the "graph database" is a choice to defend on query shape.

### 2. Access-scoped context: entitlements and delegation

- **Structural reason:** authorization is a relationship graph. Google's Zanzibar
  "scales to trillions of access control lists and millions of authorization requests per
  second" with p95 under 10 ms (USENIX ATC 2019,
  https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/)
  **[peer-reviewed]**. Group nesting, folder inheritance and agent-on-behalf-of-human
  delegation are paths of unknown length **[reasoning]**.
- **Evidence and deployments.** Glean's platform "now centers on a permissions-aware
  knowledge graph" (Futurum, 2026-04-03,
  https://futurumgroup.com/insights/glean-doubles-arr-to-200m-can-its-knowledge-graph-beat-copilot/)
  **[analyst, with disclosure]**; Glean's own page claims "permissions-enforced enterprise
  search" and "multi-hop reasoning across projects, people, documentation"
  (https://www.glean.com/enterprise-context/enterprise-graph) **[vendor]**. Neo4j Context
  Engine claims "Built-in governance" so agents reach only authorized data (an unpublished working note, E1) **[vendor]**. No independent benchmark of
  permission-correct agent context was found (searched: Glean permissions benchmark, RAG
  authorization evaluation).
- **Counter-argument.** The standard RAG pattern needs no graph database: OpenFGA
  pre-filters with ListObjects ("pass those IDs as a filter to the vector search") or
  post-filters with BatchCheck, over-fetching "2-3x your target count"
  (https://openfga.dev/docs/modeling/agents/rag-authorization) **[official docs]**;
  `langchain-spicedb` does the same with SpiceDB (https://pypi.org/project/langchain-spicedb/,
  seen in search results only). The graph lives in the ReBAC engine, and the vector store
  takes a flat ID filter.
- **Verdict [reasoning]:** decisive as a requirement, not as a product category. The
  thesis-worthy claim is that context assembly must walk the entitlement graph at assembly
  time, every time, in code (the harness), never as an optional tool the model may skip.
  That is the clean argument for deterministic assembly, and it holds whether the ACL graph
  sits in Neo4j or in a Zanzibar-style service.

### 3. Provenance and lineage of the context itself

- **Structural reason [reasoning]:** "fact derived from episode, written by agent X, from
  source Y, superseded by fact Z" is a chain of relationships; answering "why did the agent
  believe this" is a backward walk.
- **Evidence.** *Why Neighborhoods Matter* finds "uncited traversal context also shapes
  answers, so provenance should cover the path" (arXiv 2605.15109, per the fact sheet claim
  6) **[preprint]**. "The Misattribution Gap": with poisoned shared vector memory,
  attribution tools "blamed the model in all 64 documented failures" (arXiv 2605.22842, fact
  sheet claim 7) **[preprint, authors' figures]**. The papers that treat provenance as
  required record the writing agent per record (an unpublished working note, lines 34 to 41) **[working note]**.
- **Counter-argument:** an append-only log with foreign keys records the same chain; the
  walk is short for most audits **[reasoning]**.
- **Verdict:** strong as a design reason, thin on measured outcomes. Pair with use case 2;
  "answers with receipts" is the demo (idea bank entry 4).

### 4. Multi-hop and comparison questions over linked entities

- **Evidence.** Han, GraphRAG-Bench and RAGSearch above all agree on the direction. The one
  deployment with a measured business outcome: LinkedIn's customer-service QA built a graph
  from ticket structure and inter-ticket links, reported MRR up 77.6% and "median per-issue
  resolution time" down 28.6%, in use "for about six months"
  (https://arxiv.org/abs/2404.17723, ACM DOI 10.1145/3626772.3661370) **[peer-reviewed per
  the ACM DOI; author-reported deployment figures]**.
- **Counter-arguments:** agentic multi-round search narrows the gap (RAGSearch); KG
  triplets alone lose (Han); community global summaries hallucinate on null questions
  (19.27); construction costs up to $13.19 per 1M tokens (RAGSearch).
- **Verdict [reasoning]:** wins when the links exist in the source (ticket IDs, citations,
  foreign keys) and are lifted deterministically; much weaker when an LLM must invent them
  from prose.

### 5. Temporal supersession of facts

- **Design case:** bi-temporal edges keep "what was true when" and "when we learned it"
  (Graphiti; fact sheet claim 4). Merge Without Measure shows history is needed for lookback
  questions (deletion loses 1:10) **[preprint]**.
- **Measured case:** weak. Zep's own LongMemEval gains are large on temporal reasoning
  (45.1 to 62.4) but knowledge-update is mixed (+5.1 with gpt-4o, -2.5 with gpt-4o-mini)
  **[vendor]**; on MemoryAgentBench's supersession task Zep scored 7% single-hop, below
  BM25's 48% **[preprint]**; the best independent fix (2606.01435) is an assembly-step
  change, not a store **[workshop]**.
- **Verdict:** keep as a supporting argument for the store's data model, not a headline use
  case. In the author's architecture it belongs in the engine's assembly policy (resolve the
  current value before the agent sees it), the step where 2606.01435 measured its gain.

### 6. Entity resolution across sources

- **Structural reason [reasoning]:** a resolved identity is a connected component of
  "same-as" links across sources, and every other use case above depends on it.
- **Evidence:** Merge Without Measure reviews Mem0, Graphiti, Letta, Microsoft GraphRAG,
  Cognee and LangMem: every merge threshold is "a hardcoded constant", none tied to a stated
  error rate; 15 of 16 applicable criterion-cells negative (arXiv 2612.15556) **[preprint]**.
  No deployment with measured agent outcomes was found (searched: entity resolution
  knowledge graph LLM agents 2026).
- **Verdict:** the graph is the right home for the resolved identity graph; resolution
  itself is not a graph-database win, and current memory products do it badly. An
  ontology-governed, deterministic resolution step is a real differentiator to claim.

## Where graph loses or is overkill

- **Single-hop lookup and detail questions.** Han NQ (64.78 vs 63.01), GraphRAG-Bench fact
  retrieval (MS-GraphRAG 49.29 vs RAG+rerank 60.92), MemoryAgentBench accurate retrieval
  (Mem0 32.6, Cognee 28.3, Zep 37.5 vs embeddings 54.6). Only HippoRAG-v2, a passage graph,
  holds level.
- **Unanswerable questions.** Community global answers 19.27% of null questions correctly
  vs RAG 96.01% (Han): graph summaries invite confident answers.
- **Small corpora that fit in context.** On LoCoMo (about 26k tokens per conversation),
  full context 72.90 beat Mem0g 68.44, at 17.1 s vs 2.6 s p95 (Mem0 paper) **[vendor]**. In
  Zep's own results, full context beat Zep on single-session-assistant (94.6 vs 80.4)
  **[vendor]**. Letta's filesystem agent reported 74.0% on LoCoMo vs 68.5% for Mem0's graph
  variant (fact sheet claim 10, **[vendor]**; letta.com returned 403 on 2026-12-19). The
  crossover is somewhere past the size where long context degrades: LongMemEval S (about
  115k tokens) cost GPT-4o about 30% accuracy (fact sheet claim 1) **[peer-reviewed]**.
- **Cost of LLM extraction.** GraphRAG $13.19 and 1.72 h per 1M tokens vs LinearRAG $0
  (RAGSearch); MS-GraphRAG global about 331,375 prompt tokens per query vs 879 for RAG
  (GraphRAG-Bench); Zep's store over 600k tokens for 26k of conversation (Mem0 paper,
  **[vendor]**); Graphiti one LLM call per episode, 0.5 to 2 s each (findings note)
  **[working note]**. Microsoft's answer, LazyGraphRAG, claims indexing "identical to vector RAG
  and 0.1% of the costs of full GraphRAG", on its own 100-query AP-news eval
  (https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/,
  2024-11-25) **[vendor]**.
- **Unstructured semantic similarity.** No benchmark read shows a graph improving "find
  text like this"; the graph variants that do well (HippoRAG2) keep dense passage retrieval
  inside them **[reasoning from the tables above]**.
- **Graph as an optional tool.** 58% non-adoption (CodeCompass); negative resolve rate
  (mcpbr). This is a loss for "give the agent a graph tool", and a reason to "assemble
  from the graph in the harness" instead **[reasoning]**.
- **Benchmark noise.** LoCoMo's answer key and judge (Penfield) and the 84 / 75.14 / 58.44
  dispute mean no cross-vendor memory ranking is safe to cite.

## Landscape and what is original

### Who already claims graph plus ontology plus a context layer

| Who | What it claims | Ontology? | Store | Stage / source |
|---|---|---|---|---|
| Neo4j Context Engine | "knowledge layer", six-layer business ontology, GraphRAG retrievers, memory, context over MCP; "An embedded Neo4j database ships with Context Engine" | Yes, predefined six layers | Neo4j | Private preview; an unpublished working note (E1 to E4) **[vendor]** |
| Microsoft Fabric IQ | "context on the state of your business"; Ontology (preview) binds entity types, relationships and rules to live data; Graph for impact chains; agents | Yes, RDF/OWL import | Fabric Graph on OneLake | Ontology in preview; Learn page updated 2026-11-20 **[official docs]** |
| AWS Context and Context Ontology Accelerator | Ontology "stored in a knowledge graph you own", W3C standards, MCP server; accelerator Apache-2.0 | Yes | Customer-owned KG | Accelerator GA 2026-07-31 (https://aws.amazon.com/about-aws/whats-new/2026/07/aws-context--ontology-accelarator-generally-available) **[official]**; AWS Context status conflicting in search summaries |
| TrustGraph | "A context graph connects business entities, relationships and evidence"; "uses W3C OWL and RDFS ontologies to guide extraction"; agents "execute your logic deterministically" | Yes, OWL/RDFS | Cassandra plus Qdrant | Apache-2.0, 3,595 stars (https://trustgraph.ai/; GitHub API 2026-12-19) **[vendor]** |
| Zep / Graphiti | "The Context Lake unifies business data into governed context graphs for agents" (https://www.getzep.com/); Graphiti temporal KG | Custom entity types | Neo4j, FalkorDB, Neptune or Relate | Graphiti 33,668 stars **[vendor]** |
| Cognee | Memory layer; optional RDF/OWL ontology grounding, `ONTOLOGY_MODE=strict` drops unmatched entities (https://docs.cognee.ai/core-concepts/further-concepts/ontologies) | Optional | Ladybug default, Neo4j supported | 34,075 stars **[official docs]** |
| Glean | Enterprise Graph, permissions-aware, personal graphs, multi-hop; neither "ontology" nor "context engine" on the page | No (ML-inferred entities) | Proprietary | **[vendor]** |
| Microsoft GraphRAG / LazyGraphRAG, LightRAG | Retrieval methods, not context engines | No | Files / pluggable | graphrag 37,142 and LightRAG 41,225 stars (GitHub API 2026-12-19) |
| Mem0 | Graph memory removed from the OSS SDK; Platform-only | No | Mem0 Platform | memory-market note **[official docs, via working note]** |
| Letta | Memory blocks and files; no graph | No | Postgres with pgvector | memory-market note |
| Kùzu | Embedded graph DB; repo archived (`archived: true`, last push 2025-10-10, GitHub API 2026-12-19); Apple agreed in October 2025 to buy the company (University of Waterloo news, 2026-02-24, https://uwaterloo.ca/computer-science/news/waterloo-based-graph-database-start-up-kuzu-acquired-apple) | n/a | n/a | Forks: LadybugDB (Cognee's default), RyuGraph |

Answer to "who already claims graph + ontology + context engine": at least five vendors
make the combined claim in 2026, Neo4j's own Context Engine first among them, with
Microsoft (Fabric IQ), AWS (Context plus the Ontology Accelerator), TrustGraph and Zep
("context graphs") close behind. The phrase "context engine" itself was found only on
Neo4j's product in the pages read; TrustGraph uses "context engineering" and Zep "context
graphs". The term is not ownable and the architecture is not novel at the central-graph
level.

### What would be original in the author's version

Searched for prior art on 2026-12-19: per-agent private memory with promotion to shared
memory (arXiv search, "multi-agent memory private per-agent store shared memory sync
subagent knowledge graph"), "context engine" with ontology, and unpublished working notes on Relate
sync and multi-agent memory.

- **Already exists, so not original:**
  - Central graph plus ontology plus context over MCP (table above).
  - An embedded database inside a context product (Neo4j's own Context Engine page, E3).
  - Embedded per-repo graphs for coding agents (GitNexus on LadybugDB, code-graph-rag,
    CodeGraphContext; fact sheet claim 13) and Relate's per-project `memory.rl` with
    `SUPERSEDES` (fact sheet claim 16).
  - Private-local plus shared memory for agents, without graphs: Muffin keeps "private
    reasoning" local and shares findings through a buffer, best in 17 of 20 settings
    (https://arxiv.org/abs/2610.31355) **[preprint]**; CoMem shares only "widely proven
    ideas" from private stores (https://arxiv.org/abs/2609.15009, submitted to AAAI 2027)
    **[preprint]**; Anthropic isolates subagent contexts and passes references, and Harrison
    Chase notes "read actions are inherently more parallelizable than write actions"
    (multi-agent note lines 242 to 252) **[vendor/community, via working note]**.
  - Relate's `pull` (a Cypher-scoped subgraph into an empty local store) and `push`
    (merge on uniqueness keys, never deletes on the remote, `add`/`replace`/`skip`
    policies, no change log or concurrent-merge) (an unpublished working note, lines 31 to 51, live-tested 2026-11-21)
    **[corpus, official docs plus live run]**.
- **Not found in any source read, so plausibly original [reasoning]:** the combination of
  (1) a harness-side engine that assembles context deterministically, so the agent never has
  to decide to call the graph (the answer to CodeCompass's 58% and to mcpbr); (2) a
  per-sub-agent embedded graph seeded by an entitlement-filtered, ontology-typed pull of
  exactly the subgraph that sub-agent's task needs (use cases 1 and 2 at once); and (3) a
  push-back of only validated, provenance-stamped facts (agent id, episode, source) under
  the central graph's authority, which matches the read-parallel, write-serialized pattern
  and the open consistency problem (arXiv 2603.10062, fact sheet claim 8). Muffin and CoMem
  have the private/shared split but no graph, no ontology and no entitlement scoping; the
  central-graph vendors have ontology and governance but no per-sub-agent store.
- **Gaps to state honestly:** a Relate store takes one writer and one graph, pull refuses a
  non-empty store, push never syncs deletions and has no merge of concurrent edits (sync
  note; fact sheet claim 15). No benchmark yet shows that a per-sub-agent graph beats a
  per-sub-agent prompt built from the same central query; that is the measurement the
  paper would need to make the originality claim stick.

## Sources

All read 2026-12-19 unless noted.

Papers and preprints
- Han et al., RAG vs. GraphRAG, KDD 2026: https://arxiv.org/html/2502.11371v4
- Xiang et al., GraphRAG-Bench, ICLR 2026: https://arxiv.org/html/2506.05690v3 ; https://www.iclr.cc/virtual/2026/poster/10007992
- Fan et al., RAGSearch: https://arxiv.org/abs/2604.09666 ; https://arxiv.org/html/2604.09666
- Akarsu et al., requirements traceability: https://arxiv.org/html/2608.00705
- Hu, Wang, McAuley, MemoryAgentBench: https://arxiv.org/abs/2507.05257 ; https://arxiv.org/html/2507.05257v4
- Reddy and Challaram, post-retrieval assembly (COLM 2026 workshop): https://arxiv.org/abs/2606.01435
- Zep paper: https://arxiv.org/html/2501.13956v1
- Mem0 paper: https://arxiv.org/html/2504.19413v1
- Izgorodin and Timoshina, Merge Without Measure: https://arxiv.org/abs/2612.15556 ; https://arxiv.org/html/2612.15556
- Chen et al., Is GraphRAG Needed? (ACL 2026 GEM workshop; abstract only, not used for figures): https://arxiv.org/abs/2606.25656
- CodeCompass: https://arxiv.org/abs/2602.20048v1
- Codebase-Memory: https://arxiv.org/abs/2603.27277
- mcpbr: https://zenodo.org/records/18627369
- Xu et al., LinkedIn KG RAG for customer service: https://arxiv.org/abs/2404.17723
- Zanzibar, USENIX ATC 2019: https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/
- Muffin: https://arxiv.org/abs/2610.31355
- CoMem: https://arxiv.org/abs/2609.15009
- Self-Context (single working graph, no sub-agents; read, not cited above): https://arxiv.org/abs/2612.01681

Vendor, official and press
- getzep/zep-papers issue 5 (via `gh issue view`): https://github.com/getzep/zep-papers/issues/5
- Zep blog: https://www.getzep.com/blog/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/
- Zep home: https://www.getzep.com/
- Mem0 comparison page (no LoCoMo dispute figures on it): https://mem0.ai/blog/zep-vs-mem0-which-ai-memory-layer-should-you-choose
- Penfield LoCoMo audit: https://dev.to/penfieldlabs/we-audited-locomo-64-of-the-answer-key-is-wrong-and-the-judge-accepts-up-to-63-of-intentionally-33lg
- Anthropic, effective context engineering: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Pragmatic Engineer, Boris Cherny episode: https://newsletter.pragmaticengineer.com/p/building-claude-code-with-boris-cherny
- GitLab Orbit: https://about.gitlab.com/blog/introducing-gitlab-orbit/
- SiliconANGLE on Blitzy: https://siliconangle.com/2026/09/28/knowledge-graphs-blitzy-coding-agents-codebase-context-neo4jgraphsummit/
- Microsoft Sentinel blog (no "blast radius" phrase found on it): https://www.microsoft.com/en-us/security/blog/?p=141742
- Microsoft Fabric IQ: https://learn.microsoft.com/en-us/fabric/iq/overview
- Microsoft LazyGraphRAG: https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/
- AWS Context Ontology Accelerator: https://aws.amazon.com/about-aws/whats-new/2026/07/aws-context--ontology-accelarator-generally-available
- TrustGraph: https://trustgraph.ai/
- Cognee ontologies: https://docs.cognee.ai/core-concepts/further-concepts/ontologies
- Glean Enterprise Graph: https://www.glean.com/enterprise-context/enterprise-graph
- Futurum on Glean: https://futurumgroup.com/insights/glean-doubles-arr-to-200m-can-its-knowledge-graph-beat-copilot/
- OpenFGA RAG authorization: https://openfga.dev/docs/modeling/agents/rag-authorization
- PostgreSQL SQL/PGQ revert: https://www.postgresql.org/message-id/E1x3f62-00000003sxF-0zQO@gemulon.postgresql.org
- University of Waterloo on Kùzu: https://uwaterloo.ca/computer-science/news/waterloo-based-graph-database-start-up-kuzu-acquired-apple
- GitHub API (`gh api repos/<repo>`), 2026-12-19 00:30 UTC: kuzudb/kuzu, microsoft/graphrag, HKUDS/LightRAG, trustgraph-ai/trustgraph, letta-ai/letta, topoteretes/cognee, getzep/graphiti
- Refused: https://www.letta.com/blog/benchmarking-ai-agent-memory (HTTP 403); https://mem0.ai/blog/ai-memory-benchmarks (HTTP 404)


## Corrections, 2026-12-19

Verification passes later the same day corrected this note. The traceability passages above
were rewritten, an unsupported AWS quotation was removed, and two facts are restated here:

- AWS Context (managed service, generally available 2026-12-01) and the Context Ontology
  Accelerator (open source, 2026-07-31) are two releases. See `aws-context.md`.
- dbt's 0 percent on many-hop questions was its semantic layer, not SQL; text-to-SQL scored
  70 and 100 percent on those questions. See `sql-multi-hop-evidence.md`.
