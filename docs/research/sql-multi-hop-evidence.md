---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Verification research for the context engine paper (`design-outline.md`). -->
<!-- ABOUTME: Every source was read 2026-12-19; each claim carries its evidence label. -->

# 8. SQL, SQL/PGQ and recursive CTEs against a graph for multi-hop retrieval

Verification of the talk claim "for multi-hop retrieval (3+ hops, variable length), relational
databases and SQL do not do as well as a graph". All sources read 2026-12-19 unless stated.
Labels: [standard], [official docs], [peer-reviewed], [preprint], [vendor], [community],
[mailing list] (primary project record), [own reasoning]. Source numbers refer to the Sources
list at the end; S-numbers in the form "ontology-evidence S4" refer to
`ontology-evidence.md`.

## Verdict

- The claim as worded ("relational databases and SQL do not do as well") will be rebutted by a
  database audience and is only partly supported. SQL can express variable-length traversal
  (recursive CTEs) and several engines now ship graph pattern syntax. What the evidence
  supports is narrower: unbounded variable-length paths are awkward and fragile in plain SQL,
  SQL/PGQ support for them is thin or missing in most shipping engines, and LLMs answer
  relationship questions better when relationships are modeled as named edges.
- Correction to the brief: PostgreSQL 19 (released 2026-11-19) does NOT include SQL/PGQ. It was
  committed in March 2026 and reverted on 2026-09-07 (S5, S6, S7). Even before the revert it
  had no variable-length (quantified) paths, and its co-author recommended recursive CTEs for
  unbounded depth (S8, S9).
- Correction to the brief: in dbt's 2026 benchmark the "too many hops" questions scored 0% for
  dbt's semantic layer, not for SQL. Text-to-SQL scored 70.0% (Sonnet 4.6) and 100.0%
  (GPT-5.3 Codex) on them (S21). This cannot be cited as SQL failing on hops.
- The two strongest "graph beats SQL" LLM results both ran the graph arm on a relational
  engine: data.world's knowledge graph was OWL plus R2RML mappings over the SQL tables
  (ontology-evidence S1), and Rox's graph arm was SPARQL over an OWL ontology translated to
  SQL on Snowflake by Ontop (S22). Rox's SQL arm failed because the three relationship edges
  were not in the SQL schema at all (S22). They measure the graph data model plus curated
  edges, not a graph database. [own reasoning from the stated methods]
- Fair claim: "you need relationships modeled as first-class, named edges and a traversal
  operator for the model to use". A native graph database is one route; SQL/PGQ in
  some engines, and virtual graphs over SQL, are others. Details in the last section.

## SQL/PGQ status

### The standard

- ISO/IEC 9075-16:2023, "Property Graph Queries (SQL/PGQ)", first edition, dated 2023-06.
  Scope: "This document defines ways for the SQL language to represent property graphs and to
  interact with them." The table of contents includes Path patterns, Path pattern matching,
  Path modes, Selective path search prefixes, `<graph pattern quantifier>` and
  `<path pattern prefix>` (S1, [standard], publisher preview PDF; read with pdftotext). The
  ISO catalog page returned HTTP 403 (S2), so the date comes from the preview's cover.
- The editors' paper (Deutsch, Francis, Green, Hare, Li, Libkin, Lindaaker, Marsault, Martens,
  Michels, Murlak, Plantikow, Selmer, Voigt, van Rest, Vrgoč, Wu, Zemke) says SQL/PGQ
  "specifies how to define graph views over an SQL tabular schema, and to run read-only
  queries against them", and that GPML, the pattern language shared with GQL, requires that
  "Every unbounded quantifier ... must be contained in the scope of either a restrictor or a
  selector or both", with restrictors such as TRAIL and ACYCLIC and selectors such as ANY
  SHORTEST, so results stay finite when cycles exist (S3, [peer-reviewed per its standing as
  the SIGMOD 2022 paper; the copy read prints no venue, so the venue is from memory and
  unverified]). So the standard does define variable-length paths, cycle-safe path modes and
  shortest-path selectors.

### Implementations, as of 2026-12-19

| Engine | Status | Variable-length paths | Source |
|---|---|---|---|
| PostgreSQL | Committed 2026-03-16 (2f094e7), reverted 2026-09-07 (b1f106c, 66 follow-up commits, 15,859 lines removed). PostgreSQL 19 released 2026-11-19 with no mention of property graphs, PGQ or GRAPH_TABLE in its release notes. The Release Management Team recommended the revert over unresolved design issues (orphaned metadata after CASCADE, label scoping, pg_dump dependency loops) "to fix these things properly in 20". | Before the revert: quantified paths rejected with "element pattern quantifier is not supported" in 19beta2/beta3; co-author Bapat: "It's deferred. There is no concrete proposal ... with patch yet", workaround "recursive CTE". | S4, S5, S6, S7, S8, S9 [mailing list, official docs] |
| Oracle AI Database 26ai | Shipping. GRAPH_TABLE over SQL property graphs. | Bounded only: quantifiers `{n}`, `{n,m}`, `{,m}`, upper bound mandatory. Not supported: "Variable-length pattern matching goals (such as ANY, ALL, ALL SHORTEST, ANY CHEAPEST ...)" and "Path pattern variables". The 24.2 guide stated "the maximum upper bound limit for the quantifiers ... is 10"; the 25.1 page no longer carries that sentence, and I did not find the 26.2 table. Edge uniqueness is enforced by hand in Oracle's own example. | S10, S11, S12, S13 [official docs] |
| DuckDB + DuckPGQ | Community extension (`INSTALL duckpgq FROM community`), maintained by the CWI research group; listed for DuckDB 1.5.5 to 2.0.1. Self-described "research project" that is "still a work in progress" with "bugs, incomplete features". | Supports ANY SHORTEST and Kleene star (`->*`). A 2026 preprint notes it returns at most one path per endpoint pair (search-result summary of arXiv 2612.04185, not opened). | S14, S15 [official docs of the project]; S16 [peer-reviewed demo, PVLDB 16(12) 2023, title only] |
| Google Spanner Graph, BigQuery Graph | Shipping. GRAPH_TABLE embeds GQL inside SQL ("you can use the GQL syntax to query a property graph"). BigQuery lists SQL/PGQ G900 GRAPH_TABLE as supported. Spanner's overview says "GQL-compatible" and does not mention SQL/PGQ. | Spanner: bounded quantifier `{[lower], upper}`; path search prefixes ALL (default), ANY, ANY SHORTEST; modes WALK (default), ACYCLIC, TRAIL. Unbounded quantifiers not described. BigQuery's standards page does not mention quantified paths; not checked further. | S17, S18, S19, S20 [official docs] |
| SQL Server 2019+, Azure SQL, Fabric SQL | Proprietary T-SQL `MATCH` with `SHORTEST_PATH`, not SQL/PGQ. I found no Microsoft page announcing SQL/PGQ (searched "SQL Server 2025 SQL/PGQ"); that is a statement about the search. | Arbitrary-length patterns only inside SHORTEST_PATH, quantifiers `+` and `{1,n}`; "returns any one shortest path"; does not support all shortest paths or "all paths"; "bad plans may be generated for queries with higher number of hops". | S23 [official docs, updated 2026-10-19] |

Reading: SQL/PGQ exists as a standard with full variable-length semantics, but the shipping
SQL engines that implement it either cap it at bounded depth with no path selectors (Oracle),
dropped it from the release (PostgreSQL 19), or are research extensions (DuckPGQ). Google's
engines are the most complete, through GQL inside GRAPH_TABLE. [own reasoning]

## Recursive CTEs

What the docs say:

- PostgreSQL 19 docs: recursive queries are "evaluated iteratively" over a working table;
  "it is important to be sure that the recursive part of the query will eventually return no
  tuples, or else the query will loop indefinitely"; with cycles, "just changing UNION ALL to
  UNION would not eliminate the looping", and "The standard method ... is to compute an array
  of the already-visited values", now packaged as the `CYCLE` clause. The `LIMIT` trick for
  stopping early is "not recommended" in production and "usually won't work" when results are
  sorted or joined (S24, [official docs]). So cycle safety and path enumeration are the query
  author's job, which in an LLM pipeline means the model's job. [own reasoning]
- SQL Server's own docs warn of bad plans "for queries with higher number of hops" even with
  its graph extension (S23, [official docs]).

Measured evidence (I found no recent peer-reviewed head-to-head of a plain recursive CTE
against a native graph database at depth 3+; searched "recursive CTE" / "recursive SQL" with
Neo4j, variable-length, k-hop, SIGMOD, VLDB, GRADES; that is a statement about these searches):

- Jin and Salihoglu, PVLDB 15(5) 2022: edges as indexed adjacency pointers "can be more
  performant than value-based joins in RDBMSs"; adding predefined row-ID joins to DuckDB
  (GRainDB) "far improves the performance of DuckDB ... on relational and graph workloads with
  large many-to-many joins, making it competitive with a state-of-the-art GDBMS" (S25,
  [peer-reviewed], abstract; evaluation tables not read). The gap is an indexing and join
  strategy open to a relational engine.
- Rotschield and Peterfreund, arXiv 2505.07595 (2025): in DuckDB, unbounded cycle queries
  written in SQL ran 41.67 to 250 times slower than the same query in SQL/PGQ (Q5: 12,420 ms
  against 55.5 ms at 150 rows); in Spanner, plain SQL beat SQL/PGQ on every bounded query
  (ratios 0.04 to 0.50). Datasets were 50 to 150 rows and systems ran on different hardware,
  and the authors read cross-system results "qualitatively" (S26, [preprint]). Small, but it
  shows the same engine can be far faster on the graph form of an unbounded query.
- Zhang, arXiv 2609.01525 (2026), by the author of ClickGraph, a Cypher-to-SQL translator: on
  LDBC SNB, scaling SF1 to SF10 raised median latency about 2.5 times, except BI3, a six-hop
  chain ending in an unbounded `[:REPLY_OF*0..]` path compiled to a recursive CTE, which went
  from 1.8 s to 241 s; 15 of 41 LDBC queries fail, including five combining variable-length
  paths with later clauses; it also measured native foreign-key SQL 2.4 to 6.8 times faster
  than the node/edge encoding in Apache AGE on PostgreSQL 18.6 (S27, [preprint by a tool
  author; argues for relational engines]). In this paper fixed hops are fine in SQL;
  the failure is unbounded variable-length paths compiled to a recursive CTE.
- LDBC: all 36 audited SNB Interactive results (2020 to 2026-09-30) and the six audited SNB BI
  results are from graph systems (TigerGraph, TuGraph, GraphScope, Galaxybase and others); I
  found no audited relational result (S28, S29, [official benchmark council]). Absence of an
  audited relational entry is not evidence that relational engines are slower; nobody
  submitted one. [own reasoning]
- Not used: blog benchmarks returned by search (C# Corner "2,500x", a Postgres-vs-Neo4j blog
  at 334 ms against 28 ms, a "14,000x" LIMIT comparison) have no reproducible method or were
  not opened. [community, excluded]

## LLM query generation

Builds on `ontology-evidence.md`; items there are re-verified where cited.

- dbt Labs, 2026-04-07 (Ganz, Perigaud): "too many hops" row reads Text-to-SQL 2023 48.3%,
  Sonnet 4.6 70.0%, GPT-5.3 Codex 100.0%; semantic layer 0.0% in all three. The category is
  questions that "required too many entity hops for MetricFlow" on a 3NF schema; "Questions
  that couldn't be answered via the Semantic Layer in 2023 still can't be answered today,
  without additional modeling" (S21, [vendor]). This is evidence that hops defeat a semantic
  layer's join model, and that current text-to-SQL handled these hops on this schema.
- Rox (Manavasi Lakshminarayanan, Lin, Sridharan), page metadata Dec 18 2026, body Aug 16
  2026: 10 questions, 31 model configurations, 3,100 runs. Relationship ("unkeyed") questions:
  graph 99.9% at 5K tokens against SQL 8.9% at 103.6K; foreign-key questions both about 99%.
  The graph arm is SPARQL over OWL, translated to SQL by Ontop on Snowflake; the arms differ
  by three edges (meetingWithAccount, emailWithAccount, hasChampion), which were "absent from
  the metadata" or "not natively stored in the relational schema" on the SQL side (S22,
  [vendor]). The gap is the missing, entity-resolved edges, not SQL's traversal ability.
- Pham, Dang, Bui, Hy, arXiv 2608.26117 (2026): same 1,081 BFSI questions, GPT-4o, PostgreSQL
  SQL agent against a Neo4j Cypher agent: hard queries 80.08% Cypher against 69.07% SQL, mean
  85.57% against 73.45%. The Cypher agent got meta-error, few-shot and correction aids the SQL
  ReAct baseline did not; with Qwen-8B SQL won on medium and hard (S30, [preprint]). The
  closest same-questions test found, and confounded.
- Chakrabarti, Khan, Shi, Ozsoy, arXiv 2612.18626 (2026-12-11): Cypher2Text round trip with
  GPT-4o-mini, execution accuracy 30.40% at zero hops, 18.21% one hop, 18.01% two hops, 5.75%
  many-hop. The introduction asserts Text2Cypher systems show "weaker reliability and a higher
  risk of hallucination compared to their SQL counterparts" without an experiment for it
  (S31, [preprint]). Hop count hurts graph-query generation too.
- Text2Cypher (Ozsoy et al., Neo4j, arXiv 2412.10064): 44,387-instance dataset; fine-tuning
  improved Google-BLEU and exact match (S32, [preprint by vendor staff], abstract only).
  CypherBench's 61.58 for Claude 3.5 Sonnet is in the ontology-evidence note and not
  re-verified here.
- Spider 2.0 (ICLR 2025 Oral): o1-preview agent solved 21.3% against 91.2% on Spider 1.0 and
  73.0% on BIRD (S33, [peer-reviewed]). The leaderboard today shows 96.70 on Spider 2.0-Snow and
  76.23 on Spider 2.0-Lite, undated and self-submitted (S34, [community leaderboard]). Spider
  2.0 measures enterprise schema size and dialect, not hop count; I did not find a per-join-
  count breakdown in Spider 2.0 or BIRD (not searched exhaustively).
- data.world reruns: searches for a 2026 rerun of Sequeda et al. with GPT-5 or Claude
  ("Sequeda Allemang chat with the data benchmark 2026 rerun") returned only the 2023 report
  and the 2024 follow-up; dbt's reruns (S21) are the only 2026 reruns found.

Net: no source found isolates "graph query language beats SQL on multi-hop questions with
equal schema information". Where graph arms win big, they also had more modeled meaning or
edges. [own reasoning]

## The fair claim for the talk

Not "you need a graph database". The data.world and Rox results ran their graph arms on
relational engines; GRainDB shows the performance gap is an adjacency-index strategy an RDBMS
can adopt; Google ships graph queries inside SQL.

Not "SQL can't do multi-hop". Recursive CTEs can; dbt's text-to-SQL scored 70 to 100% on
multi-hop questions; fixed-depth joins are routine.

Defensible claims:

1. "Multi-hop questions need relationships modeled as explicit, named edges. If an edge is not
   in the schema, no query language finds it" (Rox, S22).
2. "Variable-length traversal needs a traversal operator with cycle-safe path semantics. The
   SQL standard added one in 2023 (SQL/PGQ), but as of December 2026 PostgreSQL 19 shipped
   without it, Oracle supports bounded depth only with no shortest-path selectors, and DuckPGQ
   is a research extension. Without it you hand-write recursive CTEs with your own cycle
   detection, and so does your LLM" (S5 to S13, S14, S24).
3. "A graph data model with a traversal operator is what matters; a native graph database
   delivers it today, and some SQL engines are getting there."

Suggested slide line: "SQL can walk a graph; most SQL engines can't yet do it natively, and
the LLM can only follow the edges in your model." Pre-empt the counter by naming recursive CTEs and
SQL/PGQ on the slide, with the PostgreSQL 19 revert as the current-state example.

## Sources

All read 2026-12-19.

- S1. ISO/IEC 9075-16:2023 preview PDF, first edition 2023-06: https://assets.vde-verlag.de/iec-normen/preview-pdf/info_isoiec9075-16%7Bed1.0%7Den.pdf [standard]
- S2. ISO catalog page (HTTP 403, not read): https://www.iso.org/standard/79473.html
- S3. Deutsch et al., "Graph Pattern Matching in GQL and SQL/PGQ": https://www.theoinf.uni-bayreuth.de/pool/documents/Paper2021-25/Paper2021/gql-sqlpgq.pdf [peer-reviewed, venue unverified from the copy]
- S4. PostgreSQL commit 2f094e7, 2026-03-16: https://www.postgresql.org/message-id/E1w247I-0000Tk-2Y%40gemulon.postgresql.org [mailing list]
- S5. Revert commit b1f106c, 2026-09-07: https://www.postgresql.org/message-id/E1x3f62-00000003sxD-0vdk@gemulon.postgresql.org [mailing list]
- S6. RMT revert recommendation, Plageman, 2026-09-02: https://www.postgresql.org/message-id/CAAKRu_bEtjWYWhYxSo0o_t3DaZYRQd5PkC0abA0g9Mp4+ovH0w@mail.gmail.com [mailing list]
- S7. PostgreSQL 19 release notes, released 2026-11-19: https://www.postgresql.org/docs/19/release-19.html [official docs]
- S8. Quantified paths report, 2026-08-30: https://www.postgresql.org/message-id/76d909e7-26b4-437b-82c0-24ec90ea3847%40chrisleephd.us [mailing list]
- S9. Bapat reply, 2026-09-02: https://www.postgresql.org/message-id/CAExHW5uFo%2B2x8bcBWRMMeX9S%2B0OkY6EBQ_8-f5%2BL%3Dkh%3DufwTzQ%40mail.gmail.com [mailing list]
- S10. Oracle SQL Language Reference 26, Graph Pattern: https://docs.oracle.com/en/database/oracle/oracle-database/23/sqlrf/graph-pattern.html [official docs]
- S11. Oracle Graph Developer's Guide 26.1, SQL property graph features and limitations: https://docs.oracle.com/en/database/oracle/property-graph/26.1/spgdg/supported-feature-and-limitations-when-querying-sql-property-graph.html [official docs]
- S12. Oracle 24.2 Variable Length Path Patterns (upper bound 10): https://docs.oracle.com/en/database/oracle/property-graph/24.2/spgdg/variable-length-path-patterns.html [official docs]
- S13. Oracle 25.1 Variable Length Path Patterns: https://docs.oracle.com/en/database/oracle/property-graph/25.1/spgdg/variable-length-path-patterns.html [official docs]
- S14. DuckDB community extension page, duckpgq: https://duckdb.org/community_extensions/extensions/duckpgq.html [official docs]
- S15. DuckPGQ site: https://duckpgq.org/ [official docs of the project]
- S16. ten Wolde, Szárnyas, Boncz, "DuckPGQ: Bringing SQL/PGQ to DuckDB", PVLDB 16(12) 2023: https://www.vldb.org/pvldb/vol16/p4034-wolde.pdf [peer-reviewed; title and venue from search result only, not opened]
- S17. Spanner Graph overview: https://docs.cloud.google.com/spanner/docs/graph/overview [official docs]
- S18. Spanner GQL graph patterns: https://docs.cloud.google.com/spanner/docs/reference/standard-sql/graph-patterns [official docs]
- S19. Spanner GRAPH_TABLE: https://docs.cloud.google.com/spanner/docs/reference/standard-sql/graph-sql-queries [official docs]
- S20. BigQuery Graph and ISO standards: https://docs.cloud.google.com/bigquery/docs/graph-iso-standards?hl=en [official docs]
- S21. Ganz, Perigaud (dbt Labs), "Semantic Layer vs. Text-to-SQL (2026 update)", 2026-04-07: https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026 [vendor]
- S22. Rox, "Knowledge graphs vs relational schemas": https://www.rox.com/articles/knowledge-graphs-vs-relational-schemas [vendor]
- S23. Microsoft, SHORTEST_PATH (SQL Graph): https://learn.microsoft.com/sql/relational-databases/graphs/sql-graph-shortest-path [official docs]
- S24. PostgreSQL 19 docs, WITH Queries: https://www.postgresql.org/docs/current/queries-with.html [official docs]
- S25. Jin, Salihoglu, "Making RDBMSs Efficient on Graph Workloads Through Predefined Joins", PVLDB 15(5) 2022: https://www.vldb.org/pvldb/vol15/p1011-jin.pdf [peer-reviewed]
- S26. Rotschield, Peterfreund, "Towards Cross-Model Efficiency in SQL/PGQ", arXiv 2505.07595: https://arxiv.org/html/2505.07595v1 [preprint]
- S27. Zhang, "Relational-Core Graph Analytics", arXiv 2609.01525: https://arxiv.org/html/2609.01525v1 [preprint]
- S28. LDBC SNB Interactive audited results: https://ldbcouncil.org/benchmarks/snb/interactive [official benchmark council]
- S29. LDBC SNB BI audited results (via search summary of the page): https://ldbcouncil.org/benchmarks/snb/bi [official benchmark council; page not opened directly]
- S30. Pham et al., "From SQL to Knowledge Graphs", arXiv 2608.26117: https://arxiv.org/html/2608.26117 [preprint]
- S31. Chakrabarti et al., Cypher2Text, arXiv 2612.18626: https://arxiv.org/html/2612.18626 [preprint]
- S32. Ozsoy et al., "Text2Cypher", arXiv 2412.10064: https://arxiv.org/abs/2412.10064 [preprint, vendor staff]
- S33. Lei et al., "Spider 2.0", arXiv 2411.07763, ICLR 2025 Oral: https://arxiv.org/abs/2411.07763 [peer-reviewed]
- S34. Spider 2.0 leaderboard: https://spider2-sql.github.io/ [community leaderboard]
