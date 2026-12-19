---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Verification research for the context engine paper (`design-outline.md`). -->
<!-- ABOUTME: Every source was read 2026-12-19; each claim carries its evidence label. -->

# Search engines (Elasticsearch, OpenSearch) vs graphs on multi-hop retrieval

All sources read 2026-12-19 unless stated. Labels: [official docs], [vendor blog],
[peer-reviewed], [preprint], [community], [reasoning]. Raw page extracts used for quoting are in
scratch files that are not part of this repository.

## Verdict

**Partly true, overbroad as worded.** Three separate claims hide inside it:

1. **Capability (true for Elasticsearch, no longer clean for OpenSearch).** Elasticsearch 9.x has
   no operator that follows a chain of relationships to arbitrary depth. Its relationship
   features are term co-occurrence (Graph explore), one-level equality joins at query time
   (ES|QL `LOOKUP JOIN`), copy-at-ingest (enrich), and parent-child or nested inside one index,
   which its own docs tell you not to use to model relations. A 3-hop chain means flattening it
   into documents at write time or running one query per hop from the application. OpenSearch
   did add a recursive traversal: PPL `graphLookup` (BFS, `maxDepth`), shipped in 3.6 and still
   marked experimental in the 3.10 docs. "OpenSearch cannot traverse relationships" would be
   false as of December 2026.
2. **Retrieval quality on multi-hop text QA (true, with a caveat about what "graph" means).**
   Measured: BM25 run in Elasticsearch trails graph-based retrieval (HippoRAG) on MuSiQue and
   2WikiMultiHopQA, and iterative BM25 (IRCoT) narrows but does not close the gap. But the
   "graph" in these papers is an LLM-extracted entity graph with Personalized PageRank, not a
   graph database traversal. Plain KG-triplet traversal lost to plain RAG on MultiHop-RAG
   (41.2 vs 67.0). Graph-memory products (Zep, Mem0, Cognee, GraphRAG) scored below BM25 on
   MemoryAgentBench's multi-hop doc QA.
3. **Explicit dependency chains (library to service to customer).** I found no benchmark that
   measures Elasticsearch or OpenSearch against a graph database on this shape. Searched:
   "benchmark Elasticsearch versus graph database multi-hop traversal query latency 3 hops
   paper" (returned graph-vs-graph and vendor benchmarks only). The case for the graph here
   rests on the capability gap in point 1 **[reasoning]**, not on a measured result.

## Elasticsearch

Current line: the `LOOKUP JOIN` reference lists features "generally available since 9.6"
**[official docs]**, so 9.6 is at least current; I did not confirm whether a later 9.x exists.

**Graph explore API: co-occurrence and significance, not path traversal.**
- API reference (v9): "Extract and summarize information about the documents and terms in an
  Elasticsearch data stream or index." `min_doc_count`: "Specifies how many documents must
  contain a pair of terms before it is considered to be a useful connection." `use_significance`:
  "Filters associated terms so only those that are significantly associated with your query
  are included." `sample_size`: "Each hop considers a sample of the best-matching documents on
  each shard." **[official docs]**
  https://www.elastic.co/docs/api/doc/elasticsearch/v9/operation/operation-graph-explore
- 8.19 reference: "Each level of nesting is considered a hop"; `sample_size` default 100; the
  significance calculation links to the `significant_terms` aggregation **[official docs, 8.19,
  older line]** https://www.elastic.co/guide/en/elasticsearch/reference/8.19/graph-explore-api.html
- Kibana Graph page: "The connection summarizes the documents that contain both vertices'
  terms." Neither path nor shortest path is mentioned. Available on Elastic Stack, "Unavailable"
  on Serverless **[official docs]** https://www.elastic.co/docs/explore-analyze/visualize/graph
- Troubleshooting: defaults "tune out noisy results" by "Only looking at samples of the
  most-relevant documents" and "Only considering terms that have a significant statistical
  correlation with the sample" **[official docs]**
  https://www.elastic.co/docs/explore-analyze/visualize/graph/graph-troubleshooting
- Reading: a "hop" here expands to terms that co-occur in a sampled, relevance-ranked set of
  documents. It answers "what is associated with X", not "what is reachable from X along typed
  edges". It samples, so it is not exhaustive **[reasoning]**.

**Join field (parent-child)** **[official docs]**
https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/parent-join
- "We don't recommend using multiple levels of relations to replicate a relational model."
- "Each level of relation adds an overhead at query time in terms of memory and computation."
- "For better search performance, denormalize your data instead."
- "Only one `join` field mapping is allowed per index."
- "Each join field, `has_child` or `has_parent` query adds a significant tax to your query
  performance."

**Nested** **[official docs]**
https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/nested
- "Nested documents and queries are typically expensive". Limits: `nested_fields.limit` default
  100, `nested_parents.limit` default 50, `nested_objects.limit` default 10000. No maximum
  depth is stated. Nested is containment inside one document, not links between documents
  **[reasoning]**.

**ES|QL LOOKUP JOIN** **[official docs]**
https://www.elastic.co/docs/reference/query-languages/esql/commands/lookup-join and
https://www.elastic.co/docs/reference/query-languages/esql/esql-lookup-join
- "Generally available since 9.1, Preview in 9.0". "If you're familiar with SQL, `LOOKUP JOIN`
  has left-join behavior."
- "Indices in `lookup` mode are always single-sharded." "The query will circuit break if there
  are too many matching documents in the lookup index". "Currently, only matching on equality
  is supported."
- Chaining is allowed: the docs' example is `FROM system_metrics | LOOKUP JOIN host_inventory
  ON host.name | LOOKUP JOIN ownerships ON host.name`.
- Recursion is not mentioned. Reading: you can write three joins for exactly three hops if
  each hop's target fits a single-shard lookup index, but there is no variable-depth or
  "until no new rows" form **[reasoning]**.
- 9.4 (blog, 5 May 2026) adds ES|QL subqueries ("run and combine independent pipelines in a
  single statement"); the post does not mention joins, knowledge graphs or multi-hop
  **[vendor blog]** https://www.elastic.co/blog/whats-new-elastic-9-4-0

**Enrich processor** **[official docs]**
https://www.elastic.co/docs/manage-data/ingest/transform-enrich/data-enrichment
- "You can use the enrich processor to add data from your existing indices to incoming
  documents during ingest." Enrich indices are "read-only". This is write-time
  denormalization, one lookup per processor **[reasoning]**.

**Elastic's own GraphRAG guidance** **[vendor blog]**
https://www.elastic.co/search-labs/blog/rag-graph-traversal (Jourdain and Monnier, 20 Jan 2025)
- Says Elasticsearch "has not been conceived for graph-based implementations"; stores triplets
  as documents and expands neighbors with repeated filtered searches, capped at 3 expansion
  phases (about 10 queries), 100 neighbors per node, under 2 s worst case on >100k documents.
- It does **not** recommend pairing with a graph database; it argues its method "avoids the
  need for a separate graph datastore".
- I found no Elastic post recommending a graph database and no 2026 Elastic knowledge-graph
  feature. Searched: "Elasticsearch Labs GraphRAG knowledge graph blog Elasticsearch graph
  traversal", "Elastic blog 2026 knowledge graph Neo4j Elasticsearch GraphRAG integration",
  "Elasticsearch 9.4 OR 9.5 OR 9.6 release highlights ES|QL join new 2026". I did not read
  9.5 or 9.6 release notes.

## OpenSearch

Current docs version: the version selector on docs.opensearch.org/latest reads 3.10; release
notes exist through 3.10.1 in opensearch-build **[official docs]**.

**PPL graphLookup: real recursive traversal, experimental** **[official docs]**
https://docs.opensearch.org/latest/sql-and-ppl/ppl/commands/graphlookup/ (3.10)
- "This is an experimental feature and is not recommended for use in a production environment."
- "The graphLookup command performs recursive graph traversal on a collection using a
  breadth-first search (BFS) algorithm." Repeats "until no new documents are found or maxDepth
  is reached"; supports `maxDepth`, `depthField`, bidirectional `<->`, `filter`.
- "At each BFS level, the query sent to OpenSearch is `bool { filter: [user_filter,
  bfs_terms_query] }`", so each hop is one search round trip.
- Limitations: "The source input, which provides the starting points for traversal, is limited
  to 100 documents". With `usePIT=false` (default) "each traversal level returns up to the
  max_result_window of the lookup index, which may result in incomplete results."
- Output is the array of reached documents (with optional depth), not the paths
  **[reasoning, from the examples]**.
- Shipped in 3.6: release notes list "graphlookup for recursive graph traversal" and "Support
  bi-directional graph traversal command `graphlookup`" (sql#5138) **[official release notes]**
  https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-3.6.0.md
  The 3.5 docs URL redirects; 3.6 returns the page. 3.7 to 3.10 release notes have no further
  graphLookup entries (grep).

**SQL and PPL joins** **[official docs]**
- Limitations (3.10): "Because OpenSearch doesn't natively support relational operations, JOIN
  queries are supported on a best-effort basis." "JOIN does not support aggregations on the
  joined result." "JOIN queries are prone to expensive index scanning operations. JOIN queries
  may experience performance issues when working with result sets larger than 5 million
  matching records." https://docs.opensearch.org/3.10/sql-and-ppl/limitation/
- PPL `join` (3.10): right side "can be either an index or a subsearch"; "right, full, and
  cross are disabled by default"; `plugins.ppl.join.subsearch_maxout` "Default is 50000".
  https://docs.opensearch.org/3.10/sql-and-ppl/ppl/commands/join/

**Agentic search** **[official docs]**
https://docs.opensearch.org/3.10/vector-search/ai-search/agentic-search/index/
- "Introduced 3.2". "A preconfigured agent reads the question, plans the search, and returns
  relevant results." The conversational agent is for when "You need multi-step reasoning";
  the flow agent uses "The QueryPlanningTool only". No graph or multi-hop traversal is
  described. This is the agent-iterates-over-search pattern, not a graph operator.

**GraphRAG on OpenSearch**: the AWS pattern I found puts the graph in Neptune and the lexical
and vector indices in OpenSearch **[vendor blog, search summary only, not opened]**
https://aws.amazon.com/blogs/opensource/unified-knowledge-graph-rag-on-aws-graphrag-and-lightrag-on-one-stack/
No OpenSearch-native GraphRAG feature found (search: "OpenSearch GraphRAG knowledge graph
agentic search blog 2026").

## Measured results

**HippoRAG (NeurIPS 2024)** **[peer-reviewed]** https://arxiv.org/abs/2405.14831
- BM25 is Elasticsearch: "For BM25, we employ Elastic Search" (appendix).
- Single-step retrieval R@5 (Table 2): BM25 41.2 / 61.9 / 72.2 on MuSiQue / 2Wiki / HotpotQA;
  HippoRAG (ColBERTv2) 51.9 / 89.1 / 77.7. ColBERTv2 beats HippoRAG on HotpotQA (79.3).
- Multi-step (Table 3) R@5: IRCoT + BM25 44.7 / 75.6 / 79.0; IRCoT + HippoRAG (ColBERTv2)
  57.6 / 93.9 / 83.0.
- Abstract: single-step HippoRAG "achieves comparable or better performance than iterative
  retrieval like IRCoT while being 10-30 times cheaper and 6-13 times faster".
- Caveat: HippoRAG's graph is LLM-extracted triples plus Personalized PageRank over passages,
  not typed traversal in a graph database **[reasoning]**.

**IRCoT (ACL 2023)** **[peer-reviewed]** https://arxiv.org/abs/2212.10509
- "We use BM25 ... implemented in Elasticsearch". Iterating retrieval with chain-of-thought
  "substantially improves retrieval (up to 21 points) as well as downstream QA (up to 15
  points)" on HotpotQA, 2WikiMultihopQA, MuSiQue and IIRC. This is the "agent queries BM25
  repeatedly" baseline, and it closes part of the gap (HippoRAG Table 3 above).

**RAG vs GraphRAG, Han et al., arXiv 2502.11371 v4 (7 Nov 2026)** **[preprint]**
https://arxiv.org/abs/2502.11371
- Retriever is dense (text-embedding-ada-002), not BM25.
- MultiHop-RAG accuracy overall (Table 2): RAG 67.02; HippoRAG2 70.27; Community-GraphRAG
  (Local) 69.01; KG-GraphRAG (Triplets only) 41.24; (Triplets+Text) 48.51.
- "RAG and GraphRAG exhibit complementary behaviors rather than a consistent winner";
  iterative retrieval (IRCoT) helps both and is "particularly important for multi-hop QA".

**RAGSearch, arXiv 2604.09666 (1 Apr 2026)** **[preprint]** https://arxiv.org/abs/2604.09666
- Dense RAG vs five GraphRAG backends under agentic search (Search-o1, GraphSearch, Search-R1,
  Graph-R1), on HotpotQA, 2Wiki, MuSiQue plus NQ, PopQA, TriviaQA. No BM25.
- Single-shot: GraphRAG "delivering an average improvement of +27.23" on multi-hop QA.
- Agentic: "the averaged Dense-GraphRAG gap on multi-hop QAs decreases from +27.23
  (single-shot) to +26.59" under GraphSearch. Conclusion: "agentic search can partially
  compensate for missing structure in dense RAG ... explicit graph-based retrieval remains
  crucial for robust multi-hop reasoning."

**MemoryAgentBench, arXiv 2507.05257 v4** **[preprint]** https://arxiv.org/html/2507.05257v4
- Table 3 (GPT-4o-mini backbone), my reading of the column order: multi-hop doc QA (MH-QA):
  BM25 56.0, HippoRAG-v2 66.0, GraphRAG 47.0, RAPTOR 38.0, Mem0 32.0, Zep 25.0, Cognee 26.0.
  FactConsolidation single / multi-hop: BM25 48.0 / 3.0, HippoRAG-v2 54.0 / 5.0, GraphRAG
  14.0 / 2.0, Zep 7.0 / 3.0.
- "all methods fail on the multi-hop situation (with achieving at most 28% accuracy)".
  FactConsolidation tests forgetting superseded facts, so it shows everything fails, not that
  graphs beat BM25.

**GraphRAG-Bench, arXiv 2506.05690** **[preprint]** https://arxiv.org/abs/2506.05690
- Abstract: "recent studies report that GraphRAG frequently underperforms vanilla RAG on many
  real-world tasks." I read the abstract only, not the tables.

**Not found:** a measured comparison of Elasticsearch or OpenSearch against a graph database on
explicit 3+ hop dependency traversal (see Verdict, point 3).

## The fair claim for the talk

What the engines do for relationships:
- Co-occurrence discovery (Elastic Graph): what terms show up together, sampled and
  significance-filtered.
- Fixed one-level joins at query time (ES|QL `LOOKUP JOIN`, OpenSearch SQL/PPL `join`),
  chainable by hand to a known depth, with single-shard and size limits.
- Write-time denormalization (enrich, nested, flattened documents): fast reads, but the chain
  is frozen at ingest and must be rebuilt when any link changes.
- An agent or application issuing one search per hop (IRCoT, agentic search). Works, costs a
  round trip and an LLM step per hop.
- OpenSearch only: experimental BFS `graphLookup`, one search per level, 100 start documents,
  reached set rather than paths.

Where they stop: no production, variable-depth traversal in Elasticsearch; no path results;
no cost model that keeps a 3-hop walk to one index lookup per edge **[reasoning]**.

Suggested wording **[reasoning]**: "Elasticsearch has no way to walk a chain of relationships:
for library to service to customer you either flatten the chain into documents when you write
them, or run one query per hop. OpenSearch added an experimental breadth-first command this
year. A graph database walks the chain in one query." For retrieval quality, if a number is
wanted: "On 2WikiMultiHopQA, BM25 in Elasticsearch found the supporting passages in the top 5
62% of the time; an entity graph found them 89% of the time (HippoRAG, NeurIPS 2024)."

Avoid: "search engines can't do relationships" (they do joins and co-occurrence), "graphs
always beat BM25 on multi-hop" (KG-triplet GraphRAG and graph-memory products lost to plain
retrieval in Han et al. and MemoryAgentBench), and any latency claim for ES vs a graph DB
(none measured that I found).

## Sources

All read 2026-12-19.

- Elastic Graph explore API v9 [official docs]: https://www.elastic.co/docs/api/doc/elasticsearch/v9/operation/operation-graph-explore
- Elastic Graph explore API 8.19 [official docs]: https://www.elastic.co/guide/en/elasticsearch/reference/8.19/graph-explore-api.html
- Kibana Graph [official docs]: https://www.elastic.co/docs/explore-analyze/visualize/graph
- Graph troubleshooting [official docs]: https://www.elastic.co/docs/explore-analyze/visualize/graph/graph-troubleshooting
- Join field [official docs]: https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/parent-join
- Nested [official docs]: https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/nested
- LOOKUP JOIN command [official docs]: https://www.elastic.co/docs/reference/query-languages/esql/commands/lookup-join
- LOOKUP JOIN guide [official docs]: https://www.elastic.co/docs/reference/query-languages/esql/esql-lookup-join
- Enrich [official docs]: https://www.elastic.co/docs/manage-data/ingest/transform-enrich/data-enrichment
- Elastic 9.4 release [vendor blog]: https://www.elastic.co/blog/whats-new-elastic-9-4-0
- Elastic Graph RAG post [vendor blog]: https://www.elastic.co/search-labs/blog/rag-graph-traversal
- OpenSearch graphLookup 3.10 [official docs]: https://docs.opensearch.org/latest/sql-and-ppl/ppl/commands/graphlookup/
- OpenSearch 3.6.0 release notes [official]: https://github.com/opensearch-project/opensearch-build/blob/main/release-notes/opensearch-release-notes-3.6.0.md
- OpenSearch SQL/PPL limitations 3.10 [official docs]: https://docs.opensearch.org/3.10/sql-and-ppl/limitation/
- OpenSearch PPL join 3.10 [official docs]: https://docs.opensearch.org/3.10/sql-and-ppl/ppl/commands/join/
- OpenSearch agentic search 3.10 [official docs]: https://docs.opensearch.org/3.10/vector-search/ai-search/agentic-search/index/
- AWS unified GraphRAG stack [vendor blog, not opened]: https://aws.amazon.com/blogs/opensource/unified-knowledge-graph-rag-on-aws-graphrag-and-lightrag-on-one-stack/
- HippoRAG, NeurIPS 2024 [peer-reviewed]: https://arxiv.org/abs/2405.14831 (tables from https://arxiv.org/html/2405.14831)
- IRCoT, ACL 2023 [peer-reviewed]: https://arxiv.org/abs/2212.10509
- HippoRAG 2, ICML 2025 [peer-reviewed]: https://arxiv.org/abs/2502.14802 (abstract only)
- RAG vs GraphRAG v4 [preprint]: https://arxiv.org/abs/2502.11371
- RAGSearch [preprint]: https://arxiv.org/abs/2604.09666
- MemoryAgentBench v4 [preprint]: https://arxiv.org/html/2507.05257v4
- GraphRAG-Bench [preprint]: https://arxiv.org/abs/2506.05690 (abstract only)
