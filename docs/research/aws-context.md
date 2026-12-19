---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Verification research for the context engine paper (`design-outline.md`). -->
<!-- ABOUTME: Every source was read 2026-12-19; each claim carries its evidence label. -->


# AWS Context at re:Invent 2026

All pages below were opened on 2026-12-19. Labels: **[official docs]**, **[vendor announcement]**,
**[press]**, **[community]**, **[reasoning]**.

## What AWS announced

**Product name: AWS Context.** Not a Bedrock AgentCore feature and not named "Ontology
Accelerator". It is a standalone service (SDK client `context`, console "AWS Context"),
announced generally available on **2026-12-01**, the opening day of re:Invent coverage.

- What's New, "AWS Context is now generally available", posted Dec 1, 2026: "a new service that
  gives your agents a shared understanding of how your business works" [S1] **[vendor announcement]**.
- AWS News Blog, Matt Wood, 02 DEC 2026, "AWS helps agents do more with your data": "AWS Context,
  now generally available, creates a living map of how a company's data connects and what it
  means. It connects to data and documents where they already live and maps the business terms,
  rules, and policies agents need to work effectively. Instead of searching isolated sources,
  agents query the graph and draw only on what's relevant to the user and the task" [S2]
  **[vendor announcement]**. Read through browser-read; WebFetch returned only navigation.
- Same post: "Context gets smarter with every use. As agents query the graph, AWS Context tracks
  which sources, rules, and relationships lead to correct answers and shares those learnings
  across the organization." [S2] **[vendor announcement]**
- Same post, the problem statement: companies give agents context "through Markdown files,
  steering files, prompts, or agent skills, each written by hand for a single agent" [S2]
  **[vendor announcement]**.
- Same post, claimed results: an internal Amazon version "for more than a year", "more than 9
  million nodes", agents found "the right dashboard 40% more often"; BBVA quote: accuracy from
  "54%" to "89% in early testing and up to 97% after corrections" [S2] **[vendor announcement;
  vendor and customer figures, not independently measured]**.
- Same post: "Context for code, coming early next year, will help software development agents
  understand how applications are built and how they operate." [S2] **[vendor announcement]**
- The service was shown in the Data and AI keynote on Dec 2, 2026 (timestamps 1:00:21 to 1:13:47),
  per an AWS Builder Center recap, which also says AWS first announced it as coming soon at the
  New York Summit in June 2026 [S10] **[community]**. The June preview claim was not confirmed
  on an AWS page.

**The Ontology Accelerator is a separate, earlier release.** What's New, "Amazon Web Services now
introduces Context Ontology Accelerator", posted July 31, 2026: "an open source accelerator that
helps organizations build an ontology of their business"; the approved ontology is stored in a
knowledge graph the customer owns, on open W3C standards, reachable through an included MCP
server; it uses Amazon Neptune as graph store, Amazon OpenSearch Serverless as vector store and
Bedrock models; Apache 2.0 on GitHub; and its "managed, user-defined ontology capability will
become a fully managed feature native to AWS Context" [S3] **[vendor announcement]**. The page
body says "introduces" and "available today on GitHub"; "generally available" appears only in
the URL slug (spelled "accelarator").

## How it works

**Retrieval is pulled by the agent through tools, not assembled before each turn.**
- "Any agent can connect through MCP tools to search the graph, retrieve from multiple sources,
  and query data directly." [S1] **[vendor announcement]**
- Docs, three retrieval modes: "Search and traversal are the low-level primitives. Use them when
  your own agent plans the retrieval"; "Agentic retrieval answers a natural-language question for
  you. Use it when a question needs more than one search or hop, or needs data from a source";
  read-only SQL via `ExecuteSql` [S4] **[official docs]**.
- Hosted MCP server at `https://context-mcp.<region>.api.aws/mcp`; tools include
  `context___SearchAgentContext`, `context___TraverseAgentContext`,
  `context___AgenticRetrieve(Stream)`, `context___ExecuteSql`, `context___RetrieveKnowledgeBase`,
  plus change-set, curation and `context___PutTrace` tools [S5] **[official docs]**.
- Bedrock AgentCore reaches it as an "AgentCore Gateway target" so an agent can "query the Agent
  context at runtime" [S6] **[official docs]**. Claude Code connects "as an MCP client", and the
  Agent SDK example pre-approves the `AgenticRetrieveStream` tool [S7] **[official docs]**. "AWS
  Context doesn't require a framework plugin" [S8] **[official docs]**. No page read describes a
  hook or pre-turn injection. AWS Quick uses an Agent Context "as a knowledge source" [S9]
  **[official docs]**; how Quick decides when to consult it is not stated there.

**Inside agentic retrieval, AWS runs its own retrieval agent that plans across sources.**
- "The AWS Context retrieval agent searches the Agent context and follows relationships. It reads
  the business rules, metrics, and skills it finds, and reads knowledge base passages. When the
  question needs data, it queries your connected data sources. It then writes an answer with
  citations." "AWS Context chooses the model, the searches the agent runs, traversal depth,
  ranking, the time budget, and the answer length." [S11] **[official docs]**
- Features page: "Automatically breaks down complex queries and retrieves from multiple sources
  connected to the context graph" [S12] **[vendor announcement]**.
- Structured questions: the agent searches the graph for tables, columns, metrics, rules and
  verified queries, "writes one read-only SQL query and runs it against the source" [S13]
  **[official docs]**. Cross-source joins over Glue, Redshift, RDS and DynamoDB tables run as one
  SQL query; sources under different identities are queried separately and combined [S14]
  **[official docs]**. Features page says data queries use "a DuckDB powered query engine" [S12].
- Routing is therefore agentic (an LLM decides per question), steerable by per-context
  "retrieval instructions" of up to 2,048 characters that say "Which sources to prefer when they
  disagree" [S15] **[official docs]**. No page read describes a deterministic rule that sends
  multi-hop questions to the graph and lookups to a simple store **[reasoning]**.

**Stores.** The Agent Context is a graph of metadata and extracted knowledge: "Your data stays in
your sources" [S16] **[official docs]**. The graph lives in Amazon Neptune Analytics [S17]
**[official docs]** ("stored in Amazon Neptune and managed for you" [S12]). Search is by keyword
and meaning (`searchType: "SEMANTIC"` appears in an API example [S15]). Sources: Glue Data
Catalog (S3, S3 Tables, Aurora, RDS, Redshift, DynamoDB), Bedrock managed knowledge bases over
SharePoint, OneDrive, Google Drive, Confluence; Salesforce named in [S1]; Snowflake Horizon and
Databricks Unity Catalog in preview [S1][S18] **[official docs]**. Structured sources become
table and column nodes "using the built-in data ontology"; unstructured text goes through
"ontology-guided extraction" [S18] **[official docs]**.

**Ontology.** Two kinds [S17] **[official docs]**:
- A built-in ontology "types the entities that AWS Context extracts" but is not imported as nodes.
- A custom ontology (preview) is imported from Turtle/OWL/RDF or induced from documents
  (`StartOntologyInduction`, draft then publish) [S17][S19] **[official docs]**. Its classes and
  properties "become nodes in the Amazon Neptune Analytics graph"; the retrieval agent reaches
  them by search and traversal, follows links from a class to "catalog tables grounded to the
  class", and receives SHACL shapes and OWL restrictions "written out in plain words", which it
  can use "as a filter in the SQL" [S17]. Equivalence and `skos:closeMatch`, `rdfs:subClassOf`
  links are explained to the agent. These additions apply "only for agentic retrieval", not to
  raw search and traversal [S17]. Ontology nodes carry no ACLs: "Anyone who can query an Agent
  Context can see the ontology" [S17].
- The features page names import of "OWL/RDF ontologies created in Context Ontology Accelerator
  (COA)" [S12] **[vendor announcement]**.

**Scoping and governance.** Every request is authorized for the signing identity, which "sees
only the entities it is allowed to see" [S4]; identity propagates "through the full retrieval
chain" [S12]. Curation policies (Cedar-style, example in [S15]) gate changes; IAM gates access
[S20] **[official docs]**. Connections and mappings can be scoped to specific tables or folders
at build time [S18]. No page read describes a per-agent or per-sub-agent working copy; scoping is
by identity and by which Agent Context an agent names in `agentContextId` **[reasoning from
S4, S5, S18]**.

## Availability and pricing

- GA: data dictionaries, query examples, retrieval instructions, curation policies with human
  review, evaluation tests. Preview: "Ontologies, learning from agent feedback, and connections to
  Amazon SageMaker AI", streaming services, Databricks and Snowflake [S1] **[vendor
  announcement]**. Features page adds "Context chat agent (Preview)" and RDS engines, Kinesis, MSK,
  Firehose as public preview sources [S12].
- Regions: "US East (N. Virginia), US West (Oregon), and Europe (Ireland)" [S1][S21]
  **[official docs]**.
- Pricing page [S22] **[vendor announcement]**: "$0.04 per agent-unit", billed per agentic
  operation; in-memory graph storage "$5 per GB-month"; graph creation and storage free for
  supported AWS structured data services; free trial of 3,750 agent units in the first 30 days.
  The What's New post: "no additional charge to create and store context graphs for eligible
  first-party AWS data and analytics services" [S1]. Queries are not free.

## Against the thesis

Thesis: a context engine that runs before every agent turn, reasons about which store to pull
from (graph for multi-hop, simple store for lookups), uses an ontology to define meaning, and
gives each sub-agent a scoped working copy pulled from a central store. **[reasoning]** throughout,
on the sources above.

| Thesis element | AWS Context | Verdict |
|---|---|---|
| Runs before every agent turn | Agent calls MCP tools or APIs when it chooses [S4][S5][S7] | Not done. Pull, not push. |
| Reasons about which store per question | Its retrieval agent decomposes questions and picks graph search, traversal, KB passages or SQL; LLM-driven, steered by free-text instructions [S11][S13][S15] | Largely done, but agentic and opaque ("AWS Context chooses..."), not a deterministic, inspectable rule |
| Graph for multi-hop, simple store for lookups | Graph holds metadata and the semantic layer; facts stay in sources and are fetched by SQL [S13][S16] | Different split: graph is the map, sources answer. Close in spirit |
| Ontology defines meaning | Custom OWL/SHACL ontology as graph nodes, grounded to tables, rules turned into SQL filters [S17] | Done, in preview. Stronger than a label list: SHACL rules feed the query |
| Central store | One governed Agent Context per business, curated, with feedback loop [S2][S18] | Done |
| Scoped working copy per sub-agent | Identity-scoped reads of the shared graph; no per-agent copy or materialized subset described | Not done |

What remains distinct in the thesis: the pre-turn trigger (deterministic context the agent did not
ask for), an explicit and testable routing rule rather than a vendor-run LLM planner, and the
per-sub-agent working copy. What AWS now owns at product level: the central governed context
graph, ontology grounding to tables, multi-source query planning and the "shared map of the
business" framing. A talk that claims "nobody does ontology plus graph plus routing for agents"
would be wrong after 2026-12-01.

## Third-party coverage

- InfoQ, Renato Losio, Dec 06, 2026: "AWS Context, now generally available, provides agents with a
  shared understanding of how an organization operates." Quotes Ran Isenberg: "AWS Context and AWS
  Continuum are the clear highlights for me." [S23] **[press]**
- eWeek, Corey Noles, Dec 1, 2026: "One of the biggest reactions I heard during Matt Garman's
  re:Invent keynote came when AWS talked about giving AI agents a map of how a business works";
  ontologies and Snowflake and Databricks connections described as preview [S24] **[press]**.
  Read through browser-read after WebFetch returned 403.
- AWS Builder Center recap, Alexander Smirnoff, Dec 3, 2026: "The announcement says nothing about
  charges for agent queries against the graph" [S10] **[community]**. The pricing page [S22] has
  since answered that ($0.04 per agent-unit).
- A dev.to-style post on wpnews.pro, Dec 2, 2026, restates the blog [S25] **[community]**.
- No independent analyst evaluation (benchmarks, critique) was found in searches for "AWS Context"
  re:Invent 2026 coverage; the accuracy figures are AWS's and BBVA's.

## Correction to the landscape note

`graph-use-cases-and-landscape.md`, lines 403 and 415, and the source at
line 499:

- "AWS Context with its Ontology Accelerator" conflates two releases. AWS Context is a managed
  service, **GA 2026-12-01** in three regions [S1]. The Context Ontology Accelerator is an
  open-source (Apache 2.0) project released **2026-07-31** [S3]; its page says "introduces" and
  "available today on GitHub", so "Accelerator GA" rests only on the URL slug.
- "AWS Context status conflicting in search summaries" is resolved: GA, with ontologies in
  preview [S1][S21].
- Storage: the accelerator stores ontologies in Neptune with OpenSearch Serverless vectors [S3];
  AWS Context stores its graph in Neptune Analytics as a managed service [S17]. "Customer-owned
  KG" fits the accelerator, not the managed service.
- Line 314's quote "shows what agents accessed and under whose authority" was not found on any
  page read. Closest verified wording: "Every answer shows which data and documents it came from"
  and "access controls determine what agents can retrieve" [S26] **[vendor announcement]**.
- Line 416's claim that "context engine" was found only on Neo4j's product still holds for AWS:
  AWS uses "context graph" and "Agent Context", not "context engine" [S1][S2][S16].

## Sources

All opened 2026-12-19.

- S1 https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/
- S2 https://aws.amazon.com/blogs/aws/aws-helps-agents-do-more-with-your-data/ (browser-read)
- S3 https://aws.amazon.com/about-aws/whats-new/2026/07/aws-context--ontology-accelarator-generally-available
- S4 https://docs.aws.amazon.com/context/latest/userguide/retrieving-context.md
- S5 https://docs.aws.amazon.com/context/latest/userguide/mcp-server.md
- S6 https://docs.aws.amazon.com/context/latest/userguide/use-aws-context-with-agentcore.md
- S7 https://docs.aws.amazon.com/context/latest/userguide/claude-agent-sdk-and-claude-code.md
- S8 https://docs.aws.amazon.com/context/latest/userguide/sdks-and-frameworks.md
- S9 https://docs.aws.amazon.com/context/latest/userguide/use-aws-context-from-quick.md
- S10 https://builder.aws.com/content/3MxF6Q3oUMigIelb03zsXYkaIxB/aws-reinvent-2026-data-and-ai-keynote-what-was-announced
- S11 https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval.md
- S12 https://aws.amazon.com/data/context/features/
- S13 https://docs.aws.amazon.com/context/latest/userguide/how-aws-context-answers-questions-over-structured-data.md
- S14 https://docs.aws.amazon.com/context/latest/userguide/combine-data-from-several-sources-in-one-question.md
- S15 https://docs.aws.amazon.com/context/latest/userguide/retrieval-instructions.md
- S16 https://docs.aws.amazon.com/context/latest/userguide/how-it-works-architecture.md
- S17 https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.md
- S18 https://docs.aws.amazon.com/context/latest/userguide/how-it-works-architecture-flow.md
- S19 https://docs.aws.amazon.com/context/latest/APIReference/API_Operations.html and
  https://docs.aws.amazon.com/context/latest/APIReference/Welcome.html (last published 2026-12-18);
  induction details from search snippets of https://docs.aws.amazon.com/context/latest/userguide/ontology-induce.md (snippet only, page not opened)
- S20 https://docs.aws.amazon.com/context/latest/userguide/governing-access.md
- S21 https://docs.aws.amazon.com/context/latest/userguide/what-is-supported-regions.html
- S22 https://aws.amazon.com/data/context/pricing/
- S23 https://www.infoq.com/news/2026/12/aws-reinvent-2026-highlights/
- S24 https://www.eweek.com/news/aws-reinvent-2026-keynote-ai/ (browser-read)
- S25 https://wpnews.pro/news/aws-re-invent-2026-data-and-ai-keynote-agent-ready-aurora-duckdb-everywhere-and
- S26 https://aws.amazon.com/data/context/

Searches run: "AWS re:Invent 2026 "AWS Context" agents announcement"; ""AWS Context" generally
available site:aws.amazon.com"; "docs.aws.amazon.com/context userguide MCP tools search traverse
ask agent context ontology"; "docs.aws.amazon.com/context userguide ontologies preview OWL RDF
ontology induction". Not opened: the user guide "what-is" page (WebFetch returned only its
title), the AWS re:Invent wrap-up on X, Investing.com transcripts.
