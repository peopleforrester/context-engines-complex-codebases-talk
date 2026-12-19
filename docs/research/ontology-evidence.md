---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Research for the context engine paper (`design-outline.md`), one of four parts. -->
<!-- ABOUTME: Every source was read 2026-12-19; each claim carries its evidence label. -->

# Is "graph + ontology" measurably better than vector RAG and a schema-less graph?

Research for the author's context-engine thesis, part 1. All sources read 2026-12-19 unless a
prior note is named. Claims carry a source key (S1, S2...) and a label: peer-reviewed,
preprint, vendor claim, official docs, community report, or own reasoning. Prior notes
already cover GraphRAG versus vector RAG in general (Han et al., GraphRAG-Bench, Edge et al.),
Text2Cypher and CypherBench, and the ontology product market. This note does not repeat them; it
addresses the narrower question of what the ontology adds.

## Verdict

The evidence supports a narrower claim than "graph with an ontology wins." Giving the model
business meaning deterministically (definitions, entity types, mappings) produces large,
repeatable accuracy gains, but the best-known test of it (data.world's 16.7% to 54.2%)
confounds meaning with graph, and a semantic layer with no graph reproduces most of the gain
on the same benchmark. The graph earns its place separately, on questions that need
relationships a fixed join model cannot express: there the semantic layer scores 0% and
curated graph edges win. On documents, ontology-guided graphs beat vector RAG in several
papers, but against a schema-less graph (Microsoft GraphRAG, LightRAG) the margin ranges
from small to none, schema-guided extraction can discard the relations a question needs, and
no study isolates the four cells (graph or not, ontology or not) on one dataset with current
models. Most of the headline numbers come from vendors. A defensible version of the thesis separates the two parts: the ontology supplies
meaning, the graph supplies relationships, and each needs its own measurement.

**Correction, 2026-12-19, after the author questioned it.** "The margin ranges from small to
none" understates this note's own evidence. In OG-RAG's Table 1, the strongest
peer-reviewed comparison read, the ontology-grounded method recalled 0.84 and 0.95 of the
needed context on Soybean and Wheat against 0.41 and 0.78 for Microsoft GraphRAG, a
schema-less graph, and GraphRAG did not finish on News. The honest reading is mixed, not
small: a large gain in that study, a tie on 20 questions in da Cruz et al., and a loss when
the schema was too narrow to keep the relations a question needed (Garimella et al., abstract
only). An ontology helps when it defines what to extract and how to query, and hurts when it
leaves out relations the questions need.

## What holds up

### 1. Deterministic business meaning beats raw schema, across several independent lines

- data.world's benchmark: 43 questions over a 13-table subset of the OMG Property and
  Casualty model; GPT-4 zero-shot reached 16.7% over SQL and 54.2% over a knowledge graph
  representation; by quadrant 25.5% vs 71.1%, 37.4% vs 66.9%, 0% vs 35.7% and 0% vs 38.7%
  (S1, preprint by vendor staff; data.world sold a knowledge-graph catalog and was bought by
  ServiceNow in 2025 per the prior ontology note). The "knowledge graph" there is an OWL
  ontology plus R2RML mappings over the SQL tables (S1, section 3.3), so it is exactly
  "graph with an ontology", not a schema-less graph.
- The follow-up adds ontology-based query checking and LLM repair: 72% accurate, plus 8% "I
  don't know", for a 20% error rate (S2, preprint by the same vendor staff).
- BIRD, peer-reviewed at NeurIPS 2023: adding external knowledge evidence (plain-text
  business definitions, no graph) raised GPT-4 execution accuracy from 30.90 to 46.35 on dev
  and 34.88 to 54.89 on test; ChatGPT from 24.05 to 37.22 on dev (S3, peer-reviewed, Table 2
  as rendered by ar5iv). This is the strongest non-vendor evidence that supplied meaning
  matters, and it involves no graph.
- dbt Labs, 2026, on data.world's own ACME dataset, 11 questions times 20 runs: semantic
  layer 98.2% (Claude Sonnet 4.6) and 100.0% (GPT-5.3 Codex) against text-to-SQL 90.0% and
  84.1% after three models were added; on the questions the semantic layer can express,
  semantic layer 87.2 to 100.0 against text-to-SQL 50.0 to 65.0 across models and effort
  levels (S4, vendor claim).
- Text2Cypher: Neo4j's schema-filtering study found shorter, pruned schemas improved
  execution accuracy for Llama-3.1-8B, and "larger models benefit less from schema
  filtering", with exact-match pruning best; figures are in charts only (S5 preprint, S6
  vendor blog). Read with the prior note's CypherBench result (61.58 for Claude 3.5 Sonnet
  zero-shot), this supports "what schema the model sees, and how much, is a lever", which
  favors a harness that assembles it deterministically. (Own reasoning.)

### 2. Ontology-grounded retrieval over documents beats vector RAG, in peer review

- OG-RAG, Microsoft Research, EMNLP 2025: the abstract reports +55% recall of accurate facts
  and +40% response correctness across four LLMs (S7, peer-reviewed; S8 confirms the same
  figures in the arXiv version). Table 1 context recall: OG-RAG 0.84, 0.95, 0.82 on Soybean,
  Wheat and News against RAG 0.22, 0.14, 0.01, RAPTOR 0.54, 0.85, 0.82 and GraphRAG 0.41,
  0.78 and did not finish within one day on News. Answer correctness on Soybean, RAG vs
  OG-RAG: Llama-3-8B 0.26 vs 0.40, GPT-4o 0.31 vs 0.48 (S8, preprint text of the same paper).
  This is the cleanest published case of ontology plus graph structure beating both vector
  RAG and a schema-less graph on the same data.
- OMD-GraphRAG, China Unicom, on MultiHop-RAG: adding ontology-guided extraction (manual,
  expert-defined schema) moved average F1 from 75.60 to 78.77, and the full system scored
  78.92 against 69.71 for LightRAG (S9, preprint; LLM judge, single run, one benchmark, by
  the authors' own statement).
- da Cruz et al. (Granter.ai): ontology-guided graphs with text chunks answered 18 of 20
  questions correctly against 12 of 20 for vector RAG (S10, preprint, one document,
  manual grading).
- OntoRAG: comprehensiveness win rates of 85% against vector RAG and 75% against GraphRAG on
  electrical relay documents (S11, preprint; abstract only read, judge not stated; LLM
  pairwise win rates are disputed in the prior research note, D4).

### 3. The graph adds something a semantic layer cannot: relationships outside the join model

- dbt's own 2026 table: on the "too many hops" questions the semantic layer scores 0.0% for
  every model, while text-to-SQL scores 70.0% (Sonnet 4.6) and 100.0% (GPT-5.3 Codex); dbt
  says such questions "still can't be answered today, without additional modeling" (S4,
  vendor claim, against its own interest). The semantic layer's determinism is bought with
  coverage.
- Rox, a CRM vendor, 10 questions on its production CRM, 3,100 runs: on questions needing
  relationship edges, a 9-class OWL ontology over Snowflake via Ontop scored 99.9% at 5.0K
  tokens against 8.9% at 103.6K tokens for SQL; on questions answerable through foreign keys
  both arms were about 99% and the graph used about 20% more tokens (S12, vendor claim). Both
  arms got the same business context, so this isolates the edges rather than the
  definitions; the edges came from offline entity resolution, so the measured gain is the
  curation work as much as the data model (Rox says as much).

### 4. A schema can make the graph cheaper to build

- BCG's HCG-RAG: schema-constrained causal graphs used 3 to 20 times fewer nodes and 8 to
  135 times fewer build-time LLM calls than MS-GraphRAG, and +6 points over embedding-only
  retrieval (S13, preprint, abstract only).
- da Cruz et al. say an ontology learned once from a relational database performed about as
  well as text-extracted ontologies and avoids ontology merging (S10, preprint; the cost
  saving is not quantified, per its own limitations).

### 5. The commercial precedent is real

- Palantir defines its Ontology as "an operational layer for the organization", mapping data
  sources into objects, properties and links, with action types and functions (S14, official
  docs). Its Q3 2026 release reports US commercial revenue of $984 million, up 148% year
  over year, total revenue $2.313 billion, and the CEO names "Foundry and Ontology" among the
  products (S15, official filing). This shows enterprises pay for an operational ontology; it
  does not show the ontology is what drives accuracy. (Own reasoning.)

## What breaks or is overstated

### 1. The "3x" headline measures meaning, not graph

- In data.world's benchmark the SQL arm received only the DDL in a one-line zero-shot prompt
  ("Given the database described by the following DDL"), while the graph arm received an OWL
  ontology describing business concepts (S1, section 4). The two arms differ in semantic
  content, not only in data model. (Own reasoning from S1's stated method.)
- A non-graph semantic layer reached 83% on the eight questions of one quadrant it could
  express in 2023 (S16, vendor claim) and 98 to 100% in 2026 (S4, vendor claim). BIRD shows
  plain-text evidence alone adds 13 to 20 points (S3, peer-reviewed).
- The baseline has moved. dbt reran text-to-SQL on the original schema: 26.9% for GPT-4 in
  2023, 62.5% (Sonnet 4.6) and 51.2% (GPT-5.3 Codex) in 2026 on the questions within the
  semantic layer's reach (S4, vendor claim). The 16.7% figure is a 2023, GPT-4, zero-shot,
  bare-DDL number and should not be presented as the current gap.
- Replication: searches for an independent rerun of data.world's benchmark (queries: the
  paper title with replication, "cwd-benchmark", "chat with the data" with GPT-4o or Claude)
  found dbt's semantic-layer reruns (S4, S16) and no third-party rerun of the graph arm. That
  is a statement about these searches, not proof that none exists.

### 2. Against a schema-less graph, the ontology's margin is small or zero

- da Cruz et al.: Microsoft GraphRAG, which imposes no domain ontology, scored 18 of 20,
  identical to both ontology-guided graphs with chunks. Without the source chunks, the
  ontology graphs fell to 4 of 20 and 3 of 20, below vector RAG's 12 of 20 (S10, preprint).
  The text, not the ontology, carried the answers.
- Garimella et al. (Amit Sheth's group), AAAI Fall Symposium 2026: on a 50-record MedHop
  ablation, a schema-free knowledge graph closed a large accuracy gap that schema-guided
  extraction left, which the authors attribute to relations discarded during schema-guided
  extraction (S17, peer-reviewed symposium; abstract page read, PDF refused with HTTP 403;
  a search summary gave the best schema-guided QA accuracy as 14% and the gap as 86 points,
  not verified in the paper).
- OMD-GraphRAG's ontology ablation is +3.17 F1 over naive RAG on one benchmark, single run,
  LLM-judged (S9, preprint). Small enough that judge variance could matter.
- Talking to GDELT: ontology-based graphs were "valuable for question-answering" but
  "automated extraction of the relevant subgraphs is challenging" (S18, preprint). That is
  the exact step the author's design depends on: pulling a subgraph for each sub-agent.

### 3. Conformance is not correctness; extraction loses facts either way

- Text2KGBench, ISWC 2023: ontology conformance 0.83 to 0.93 while fact-extraction F1 was
  0.25 to 0.35 for Vicuna-13B and Alpaca-LoRA-13B (S19, peer-reviewed; models are old). An
  extractor can respect the ontology and still be mostly wrong.
- KGGen's MINE benchmark: the best schema-free extractor retained 66.07% of facts, GraphRAG
  47.80%, OpenIE 29.84% (S20, preprint). Whatever schema is used, a third or more of the
  facts do not survive extraction into a graph.
- No 2025 or 2026 study was found that measures schema-guided against schema-free extraction
  precision and recall with current frontier models (searched: schema-guided vs schema-free
  precision recall GPT-4o 2025 2026; ontology ablation HotpotQA MuSiQue). AutoSchemaKG
  induced schemas with 92% alignment to human-crafted ones over 50 million documents with no
  manual intervention (S21, preprint), which cuts both ways: it lowers the cost of an
  ontology and weakens the idea that a hand-built ontology is a moat.

### 4. Build and maintenance cost is asserted, rarely measured

- OG-RAG's agriculture ontology was generated by a proprietary module and "reviewed and
  verified by multiple crop cultivation experts"; its authors list ontology availability as a
  limitation (S8, peer-reviewed paper). OMD-GraphRAG says its schema "relies heavily on
  manual expertise", raising cost and limiting scalability (S9, preprint).
- Thoughtworks: "Construction is a one-time event, but reconciliation is continuous" and
  "Without a steward and a regular reconciliation, the model goes stale within two quarters"
  (S22, community report; no data given). Pinecone's "No central ontologies set once and
  left to decay" is a competitor's line (prior ontology note, vendor claim).
- No study measuring ontology drift rates or maintenance hours in an LLM retrieval setting
  was found (searched: ontology maintenance cost drift enterprise LLM agents 2026). Figures
  circulating in blogs (fewer than 15% of knowledge-graph projects pass pilot; $10 to $20
  million at scale) appeared only in search summaries of secondary posts and were not
  verified.

### 5. Most of the strong numbers are vendors measuring their own category

- data.world (S1, S2), dbt (S4, S16), AtScale's 20% to 92.5% on 40 TPC-DS questions with
  Gemini 1.5 Pro (search summary of AtScale's whitepaper and release, not opened), Rox (S12),
  plus Stardog, Graphwise and Neo4j's NICD study in the prior notes. Each vendor's benchmark
  favors its own layer: a semantic-layer vendor finds semantic layers win, a graph vendor
  finds graphs win. (Own reasoning.)

### 6. The precedent's own retrieval guidance is plain RAG

- Palantir's "Ontology-augmented generation" page describes embedding search and HyDE over
  chunks, says "there is no singular 'best approach'", and recommends that if the full
  context fits, "start without search" (S23, official docs). It does not describe graph
  traversal or ontology-driven context assembly. Palantir's ontology is evidence for the
  ontology as an operational and governance layer, not for ontology-driven retrieval accuracy.

## Open questions

1. The missing experiment: one dataset, current models, four arms (vector RAG; schema-less
   graph such as GraphRAG or LightRAG; ontology-guided graph; semantic layer or plain-text
   definitions with no graph), with equal semantic content across arms and exact-match or
   execution scoring rather than LLM win rates. Nothing read runs it. The author could.
2. A fair rerun of data.world's benchmark: give the SQL arm the same business definitions
   the OWL ontology carries, use 2026 models, and see how much of the 37.5-point gap is left.
3. Does deterministic, harness-side assembly beat letting the agent call the graph? The prior
   fact sheet's CodeCompass result (58% of trials never called the graph) argues yes, but no
   study read compares the two with the same ontology.
4. How often does a pulled subgraph miss what the sub-agent needs (S18's "automated
   extraction of the relevant subgraphs is challenging"), and does the ontology make that
   selection better or only more predictable?
5. What does an ontology cost to build and keep current, in hours, for a real domain? No

## Sources

All read 2026-12-19.

- S1. Sequeda, Allemang, Jacob (data.world), "A Benchmark to Understand the Role of Knowledge
  Graphs on Large Language Model's Accuracy for Question Answering on Enterprise SQL
  Databases", arXiv 2311.07509, PDF read in full text: https://arxiv.org/pdf/2311.07509
  (preprint, vendor staff)
- S2. Allemang, Sequeda, "Increasing the LLM Accuracy for Question Answering: Ontologies to the
  Rescue!", arXiv 2405.11706, abstract: https://arxiv.org/abs/2405.11706 (preprint, vendor
  staff)
- S3. Li et al., "Can LLM Already Serve as A Database Interface? (BIRD)", NeurIPS 2023:
  https://arxiv.org/abs/2305.03111 and Table 2 at https://ar5iv.labs.arxiv.org/html/2305.03111
  (peer-reviewed)
- S4. Ganz, Perigaud (dbt Labs), "Semantic Layer vs. Text-to-SQL (2026 update)", 2026-04-07:
  https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026 (vendor claim)
- S5. Ozsoy (Neo4j), "Enhancing Text2Cypher with Schema Filtering", arXiv 2505.05118v2:
  https://arxiv.org/html/2505.05118v2 (preprint, vendor staff)
- S6. Ozsoy, "The impact of schema representation in the Text2Cypher task", Neo4j blog,
  2025-04-08: https://neo4j.com/blog/developer/schema-representation-in-text2cypher/ (vendor
  claim)
- S7. Sharma, Kumar, Li, "OG-RAG", EMNLP 2025 main, pages 32962 to 32981:
  https://aclanthology.org/2025.emnlp-main.1674/ (peer-reviewed)
- S8. Same paper, arXiv 2412.15235v1, abstract and HTML:
  https://arxiv.org/abs/2412.15235 and https://arxiv.org/html/2412.15235v1 (preprint version
  of S7; tables read here)
- S9. Wang et al. (China Unicom), "OMD-GraphRAG" (v1 titled UniAI-GraphRAG), arXiv
  2603.25152v3: https://arxiv.org/html/2603.25152v3 (preprint)
- S10. da Cruz, Tavares, Belo (Granter.ai), "Ontology Learning and Knowledge Graph
  Construction: A Comparison of Approaches and Their Impact on RAG Performance", arXiv
  2511.05991: https://arxiv.org/abs/2511.05991 and https://arxiv.org/html/2511.05991v1
  (preprint)
- S11. Tiwari, Lone, Pal, "OntoRAG", arXiv 2506.00664, abstract:
  https://arxiv.org/abs/2506.00664 (preprint)
- S12. Manavasi Lakshminarayanan, Lin, Sridharan (Rox), "Empirical Analysis of Agentic
  Retrieval: Knowledge Graphs vs. Relational Schemas in CRM Workflows":
  https://www.rox.com/articles/knowledge-graphs-vs-relational-schemas (vendor claim)
- S13. Saouda et al. (BCG), "Structure Over Scale: Schema-Constrained Causal Graphs for RAG",
  arXiv 2607.22592, abstract: https://arxiv.org/abs/2607.22592 (preprint)
- S14. Palantir Foundry docs, Ontology overview:
  https://www.palantir.com/docs/foundry/ontology/overview/ (official docs)
- S15. Palantir Q3 2026 press release, SEC 8-K exhibit 99.1:
  https://www.sec.gov/Archives/edgar/data/0001321655/000132165526000045/a2026q3ex991pressrelease.htm
  (official filing)
- S16. Ganz (dbt Labs), "Semantic Layer as the Data Interface for LLMs", 2023-11-26:
  https://roundup.getdbt.com/p/semantic-layer-as-the-data-interface (vendor claim)
- S17. Garimella, Marwah, Jain, Bansal, Sheth, "Context Matters: Evaluating LLM-Generated
  Knowledge Graph Schemas", ATRACC, AAAI Fall Symposium 2026:
  https://scholarcommons.sc.edu/aii_fac_pub/641/ (peer-reviewed symposium; the PDF at
  https://scholarcommons.sc.edu/cgi/viewcontent.cgi?article=1664&context=aii_fac_pub returned
  HTTP 403)
- S18. Myers et al., "Talking to GDELT Through Knowledge Graphs", arXiv 2503.07584, abstract:
  https://arxiv.org/abs/2503.07584 (preprint)
- S19. Mihindukulasooriya et al., "Text2KGBench", ISWC 2023 Resources Track:
  https://ar5iv.labs.arxiv.org/html/2308.02357 (peer-reviewed)
- S20. Mo et al., "KGGen", arXiv 2502.09956v2: https://arxiv.org/html/2502.09956v2 (preprint)
- S21. Bai et al., "AutoSchemaKG", arXiv 2505.23628, abstract:
  https://arxiv.org/abs/2505.23628 (preprint)
- S22. Asthagiri (Thoughtworks), "Why ontologies matter, fail, and why you should build one
  anyway", 2026-06-17:
  https://www.thoughtworks.com/insights/blog/data-strategy/why-ontologies-matter-fail-build-anyway
  (community report, consultancy)
- S23. Palantir Foundry docs, "Ontology-augmented generation":
  https://www.palantir.com/docs/foundry/ontology/ontology-augmented-generation/ (official docs)
- Also used: Microsoft Research, "LazyGraphRAG", 2024-11-25, indexing "identical to vector RAG
  and 0.1% of the costs of full GraphRAG":
  https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/
  (vendor claim; relevant to the cost of LLM extraction, not cited above)
- Search summaries only, not opened, not relied on: AtScale whitepaper and BusinessWire
  release (20% to 92.5%); Graph Praxis and Atlan posts on knowledge-graph project costs.
