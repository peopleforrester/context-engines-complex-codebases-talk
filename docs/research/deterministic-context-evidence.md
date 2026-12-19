---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Research for the context engine paper (`design-outline.md`), one of four parts. -->
<!-- ABOUTME: Every source was read 2026-12-19; each claim carries its evidence label. -->

# Part 2: deterministic, harness-side context assembly against agentic retrieval

Research for the author's context-engine thesis. All web sources read 2026-12-19 unless marked.
Labels: [PR] peer-reviewed, [PP] preprint, [V] vendor claim, [OD] official docs,
[CR] community report or secondary write-up, [R] my own reasoning, [L] local repo note.
Keys (S1, S2 ...) point into the Sources list.

## Verdict

The evidence supports a narrower claim than the thesis states. Harness-side injection
reliably fixes the adoption problem (agents skip optional retrieval tools often, and
even the agentic camp's own vendor forces a memory check through the system prompt),
and a small, query-built injection has measured wins over optional tools on some task
types. But no study found shows deterministic injection beating agentic retrieval in
general: on hard, multi-step or exploratory questions agentic search with iterative
queries wins or ties, and the one controlled ablation of "always inject" found it tied
with selective intervention, not ahead of it. The defensible thesis is a hybrid: a
deterministic, small, replaceable core injected every turn, plus a retrieval tool for
depth, with the harness owning when the core is injected and the agent owning deeper
search. "The agent cannot skip memory" holds; "deterministic is better than agentic"
does not hold as a blanket claim, and no paper found tests the hybrid against both
alone.

## What holds up

### 1. Agents under-use optional retrieval tools, measured more than once

- CodeCompass: 58.0% of graph-condition trials made zero MCP calls (S1, section 5.3)
  [PP]. Adoption by task group: G1 semantic 22.2%, G2 structural 0%, G3 hidden
  dependency 100% after a prompt rewrite that put "a mandatory checklist" at the end of
  the prompt (S1) [PP]. The abstract's own words: "the bottleneck is not tool
  availability but behavioral alignment" (S1) [PP]. The paper recommends that "the
  first tool call is structurally mandated" (tool_choice or a planning agent), and says
  "a cleaner evaluation would structurally enforce the graph call" (S1, 6.3, 6.5) [PP].
  It does not test hooks. Note its own inconsistency: section 6.3 says "61%
  tool-ignore" and "38% adoption" against 58%/42% elsewhere (S1) [PP].
- Sourcegraph CodeScaleBench (Claude Code on Haiku 4.5, 602 MCP runs): "Agents
  overwhelmingly default to keyword search"; Deep Search had 8 calls across 6 tasks,
  "effectively ignored"; semantic search used in about 42% of tasks; soft preamble
  guidance gave about 40% adoption, an all-caps preamble 90%+ (S2) [V].
- JetBrains published (May 2026) that IDE-native search made agents faster and
  cheaper, then added a correction dated July 29, 2026: "the search skill was loaded,
  but the IDE MCP tools behind it were not actually called. The agents used ordinary
  shell tools instead" (S3) [V]. The originally published adoption figures (Codex 91%,
  Opus about half, Haiku 28%) are withdrawn by that correction as evidence for the tools
  and should not be cited.
- Anthropic's memory tool: when it is enabled the API adds to the system prompt
  "IMPORTANT: ALWAYS VIEW YOUR MEMORY DIRECTORY BEFORE DOING ANYTHING ELSE" (S4) [OD].
  The vendor that wrote the just-in-time guidance does not leave the first memory read
  to the model's judgment. This is the strongest single citation for the thesis's
  premise, and it is a forcing instruction, not a measurement.
- Letta's LoCoMo agent used tool rules: "The agent must start by calling search_files"
  (S5) [V]. Another forced first retrieval inside an "agentic" design.

### 2. A deterministic injection beat an optional tool on some task types

- In CodeCompass, Condition B "prepends the top-10 BM25-ranked files to the prompt
  using the task description as the query" (S1) [PP]. That is deterministic
  harness-side injection. Architectural coverage by group: B 100.0% / 85.1% / 78.2%
  against the graph tool C 88.9% / 76.4% / 99.4% and vanilla 90.0% / 79.7% / 76.2%
  (S1) [PP]. Injection won the semantic and structural groups; the optional tool won
  only where it was adopted (G3). Completion rates: A 54%, B 62%, C 66% (S1) [PP].
  Single repository, 30 tasks, no significance tests reported, so treat as
  directional.
- [R] The thesis should cite CodeCompass for both halves: injection fixed adoption by
  construction and won two of three groups; the graph won the third only once its use
  was forced by prompt.

### 3. The author's own prototype shows the mechanism works end to end

- A `UserPromptSubmit` hook injecting graph facts let a fresh Claude Code session
  answer a multi-hop paging question; the control session without hooks answered "I
  don't know who owns nightly-reconcile" (S20) [L, prototype run 2026-12-05, five
  sessions, not a benchmark]. Read hook 0.6 to 1.4 s warm; Stop hook 2.8 to 4.9 s;
  extraction $0.00034 to $0.00061 per turn (S20) [L].

### 4. Less, focused context beats more context; harness curation helps here

- Chroma, 18 models: "model performance varies significantly as input length changes,
  even on simple tasks"; "Even a single distractor reduces performance"; LongMemEval
  focused prompts (about 300 tokens) beat full prompts (about 113k) "across all models"
  (S6) [V, research report].
- Lost in the Middle: performance "significantly degrades when models must access
  relevant information in the middle of long contexts" (S7) [PR, TACL].
- Shi et al.: "model performance is dramatically decreased when irrelevant information
  is included" (S8) [PR, ICML 2023].
- Laban et al. (from the local note): giving all shards at once recovers 95.1% of
  single-turn score, and a recap at the last turn lifts GPT-4o from 59.1 to 76.6 on
  four tasks (S21) [PR via L, ICLR 2026]. Manus: recite objectives "into the end of the
  context" with a rewritten todo.md (S9) [V]. Both support a per-turn hook that restates key
  state near the end of context.
- Reddy and Challaram (arXiv 2606.01435, which is a paper evaluated on
  MemoryAgentBench, not MemoryAgentBench itself; that benchmark is arXiv 2507.05257):
  separating LLM evidence extraction from a deterministic policy step ("select the
  candidate with the largest version serial") reached 93% single-hop and 41% multi-hop
  on FactConsolidation at 262K with gpt-4o, against best reported memory systems at 54%
  and at most 7% (S10) [PP]. The deterministic picker beat an LLM picker 78.0 to 76.0
  pooled. Caveats from the paper: its pipeline "receive[s] the freshness policy a
  priori", baselines are transcribed not rerun, and on LongMemEval knowledge-update it
  showed "no significant overall advantage" (26/45 vs 29/45, p=0.45) (S10) [PP]. This
  supports deterministic assembly of supersession (the author's slot model) more than
  deterministic retrieval.

### 5. Comparable products mostly inject a small core and expose tools too

- Zep: one context-block retrieval per turn, query built from the four most recent
  messages, block placed "after the conversation history and before the latest user
  request", and the previous turn's block is replaced, not appended (S11) [OD]. For
  complex work: "an agent plans its retrieval and makes several targeted calls through
  tools" (S11) [OD]. Its eve integration enables both the Context Block and a search
  tool by default and marks retrieved data "untrusted data, not instructions" (S12)
  [OD].
- Letta: memory blocks are "always visible - no retrieval needed"; archival memory
  "cannot be pinned to the context window" and "must be queried on-demand via tools"
  (S13, S14) [OD].
- Mem0: the quickstart has the developer call search and pass memories as context; an
  optional mode gives Mem0 to the agent as tools to "decide when to save and look
  things up" (S15) [OD].
- Glean: a separate model, Waldo, decides "what to search, where to search, and when to
  stop searching"; "The frontier model never plans a search" (S16) [V, page updated
  2026-06-04]. Retrieval is agentic but happens in the harness before the answering
  model's turn. This is a third design the thesis should name: harness-owned but not
  deterministic.
- Contextual AI Agent Composer: an example pipeline mixes a deterministic
  `CreateMessageHistoryStep`, an agentic research step that chooses searches, and a
  generation step; the pattern "separates research (tool use) from response generation"
  (S17) [OD].
- Neo4j Context Engine: the product page says it serves context "to any agent over MCP
  and APIs, with GraphRAG retrievers and headless or CLI operation" and ships an
  embedded Neo4j database; private preview (S18) [V]. No public page read says whether
  context is pushed into the turn or pulled as a tool; MCP delivery reads as tool-style
  exposure, with injection left to the integrator [R].

## What breaks or is overstated

### 1. "Deterministic beats agentic" is not what the evidence shows

- Claude Code dropped RAG for agentic search. Boris Cherny on Latent Space (May 7,
  2025): early versions "actually used RAG"; agentic search "outperformed everything.
  By a lot", and in the same breath, "This was just vibes, so internal vibes" (S22)
  [CR, podcast transcript; no published benchmark]. Reasons given: the indexing step,
  "the code drifts out of sync", and security of the index; cost: "at the cost of
  latency and tokens" (S22). Orosz's summary adds "local vector databases, recursive
  model-based indexing" were tried, with "stale indexes, permission complexity" (S23)
  [CR]. Do not present "outperformed everything" as a measured result.
- Anthropic's guidance contrasts just-in-time retrieval with "embedding-based
  pre-inference time retrieval" and recommends a hybrid: CLAUDE.md "naively dropped
  into context up front" while "glob and grep" retrieve just in time; it concedes
  "runtime exploration is slower than retrieving pre-computed data" and that hybrid
  "might be better suited for contexts with less dynamic content, such as legal or
  finance work" (S24) [OD/V, Anthropic engineering post, 2025-09-29]. Anthropic's own
  position is hybrid, not either pole.
- Letta: a filesystem agent with grep and semantic search tools, iterating its own
  queries, scored 74.0% on LoCoMo (gpt-4o-mini), above Mem0's reported 68.5% for its
  graph variant; Letta's reading is that whether an agent can "effectively use a
  retrieval tool (knowing when and how to call it)" matters more than "knowledge graphs
  vs vector databases" (S5) [V]. Mem0 has since published higher numbers (S25, [CR],
  not verified at Mem0's own page), so the gap is dated.
- ContextBench (1,136 tasks, 66 repos): "sophisticated agent scaffolding yields only
  marginal gains in context retrieval" and "substantial gaps exist between explored and
  utilized context" (S26) [PP]. Retrieval quality, not who triggers it, is often the
  constraint.
- Khatri (REALM 2026): context strategy "does not measurably change correctness" for
  Claude Code or Codex, bounded to about 10 to 15 points by equivalence testing, over
  288 runs (S27) [PR, workshop]. Injected context did not move outcomes there.

### 2. Always-on injection ties selective injection; it does not win

- Wu et al. (arXiv 2607.08716), tau2-Bench, Sonnet 4.5 action agent, Opus 4.6 memory
  agent: baseline 57.5 macro; selective intervention 64.3; "Always inject (forced
  reminder every step)" 63.5 macro, 61.5 micro (selective 61.2 micro); Mem0 general
  retrieval 62.1 macro (S28) [PP]. The authors say the micro lead of always-inject "is
  within expected run variance" and selective silence is better on the macro average.
  Their introduction: surfacing too much "can distract the agent from local progress".
  Every memory variant beat no memory; the difference between injection policies is
  small. Note this "injection" is an LLM memory agent's reminder, not a deterministic
  query.
- Shi et al. and Chroma (S6, S8) cut against injecting every turn regardless of
  relevance: an irrelevant injected fact is a distractor. Self-RAG names the flaw as
  "indiscriminately retrieving and incorporating a fixed number of retrieved passages"
  (S29) [PP as the arXiv page shows; venue not verified here]. SMART reports the
  opposite tool failure, overuse: its method cut tool use 24% while improving
  performance over 37% (S30, abstract per search summary; ACL 2025 Findings per arXiv
  comments) [CR, abstract not opened directly].

### 3. Failure modes specific to per-turn deterministic injection

- Query construction. [R] A hook that embeds only the user prompt fails on prompts
  such as "yes, do that" or "continue": the query carries no entities. Zep builds its
  query from the last four messages (S11) [OD]; Letta credits agents with rewriting
  questions into better queries ("Calvin motivation setbacks") (S5) [V]. The author's
  read hook embeds the prompt only (S20) [L].
- Accumulation and token cost in Claude Code. Hook `additionalContext` is capped at
  10,000 characters, and "Claude Code saves the injected text in the session
  transcript"; on resume it replays saved text rather than re-running the hook (S31)
  [OD]. [R] So each turn's injection persists for the session: twenty turns of a
  2,000-character block is about 40,000 characters of mostly repeated memory, and Zep's
  "replace the previous block" pattern (S11) is not available through this hook as far
  as the docs read show. Stale facts from earlier turns stay visible after a
  supersession, which works against the slot model. Partial mitigation is the "never
  repeat a known fact" logic already in the prototype (S20) [L].
- Cache. Manus: "the KV-cache hit rate is the single most important metric for a
  production-stage AI agent"; "Keep your prompt prefix stable"; "Make your context
  append-only" (S9) [V]. [R] A UserPromptSubmit injection sits beside the new prompt,
  so it does not break the cached prefix, but any design that rewrites the system prompt
  or tool list per turn would. Zep's eve guide says a fixed message position "preserves
  the prompt cache" (S12) [OD].
- Latency. The author's read hook adds 0.6 to 1.4 s warm and 4.5 s cold per prompt; the
  write hook 2.8 to 4.9 s after each turn (S20) [L]. Claude Code's UserPromptSubmit
  has a 30-second default timeout (S31) [OD]. Predictive prefetching is a published
  mitigation: up to 43.5% end-to-end latency reduction against synchronous RAG (S32)
  [PP, page says accepted at ICML 2026].
- Poisoning amplification. MPBench: "agents designed to write and retrieve memory more
  aggressively are more exploitable", and "a single adversarial memory write can exert
  long-term influence" (S33) [PP; no numbers on the abstract page]. MINJA shows memory
  injection through queries alone, without write access (S34) [PP]. [R] Injection on
  every turn is the most aggressive read policy there is: one bad fact reaches every
  turn without the agent choosing it. The prototype already hit a small version of this,
  "memory that re-records itself" (the echo failure) (S20) [L]. Zep's countermeasure is
  to inject as untrusted user-role data, never in the system prompt (S12) [OD].
- Forcing has its own failure. CodeScaleBench's all-caps preamble raised adoption to
  90%+ but caused "MCP death spiral" failures when mirrors or repo names were broken
  (S2) [V]. [R] A hook cannot spiral the same way (it runs once per turn), but forced
  retrieval with a bad store produces confident wrong context on every turn.

### 4. Claims in the thesis framing to fix

- "58% never called it" is right for CodeCompass Condition C overall, but adoption was
  0% on structural tasks, 22% on semantic and 100% on hidden-dependency once the prompt
  was rewritten (S1). Saying "58%" without the split overstates how prompt-proof the
  problem is; the paper itself raised adoption to 100% on G3 with a prompt change.
- MemoryAgentBench is arXiv 2507.05257 (ICLR 2026) (S21) [L]; arXiv 2606.01435 is a
  separate paper that uses it (S10). Cite them as two works.
- [R] The CodeCompass, Letta and Anthropic memory-tool results all describe forcing one
  retrieval at the start with the agent writing the query. That is a different design
  from a hook that writes the query itself, and the evidence for "forced start" is
  stronger than the evidence for "harness-built query".

## Open questions

1. No study found compares (a) inject only, (b) tool only, (c) small inject plus tool on
   the same tasks. Searched: "pre-retrieval plus retrieval tool ablation", "memory as
   tool vs automatic memory injection", "hybrid context static map plus agentic
   search", 2026-12-19. The author's planned MCP-tool run beside the injection run (S20)
   can supply (a) and (b); adding (c) would make the demo a contribution rather than an
   illustration.
2. Does the injected block's growth in the Claude Code transcript hurt over long
   sessions, and can a hook or compaction replace earlier blocks? Docs read (S31) do not
   answer; needs a measured run.
3. Is the query better built from the prompt, the last N messages, or a small model's
   rewrite? Zep chose the last four messages (S11); no comparison found.
4. Graph-specific: does a deterministic multi-hop expansion (the author's three hops of
   OWNS, DEPENDS_ON, ON_CALL_FOR) inject more distractors than it saves on single-hop
   questions? His planned single-hop comparison (S20) addresses this.
6. Wu et al.'s always-inject reminder is LLM-written; whether a deterministic graph
   query behaves like it under the same ablation is untested.

## Sources

| Key | URL | Read | Label |
|---|---|---|---|
| S1 | https://arxiv.org/abs/2602.20048 and https://arxiv.org/html/2602.20048v1 | 2026-12-19 | preprint |
| S2 | https://sourcegraph.com/blog/codescalebench-testing-coding-agents-on-large-codebases-and-multi-repo-software-engineering-tasks (2026-03-03) | 2026-12-19 | vendor claim |
| S3 | https://blog.jetbrains.com/ai/2026/05/what-happens-when-you-give-agents-ide-native-seach-tools/ (2026-05-04, correction 2026-07-29), read through browser-read after WebFetch 403 | 2026-12-19 | vendor claim |
| S4 | https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool | 2026-12-19 | official docs |
| S5 | https://www.letta.com/blog/benchmarking-ai-agent-memory (2025-08-12), read through browser-read after WebFetch 403 | 2026-12-19 | vendor claim |
| S6 | https://www.trychroma.com/research/context-rot (2025-07-14) | 2026-12-19 | vendor claim (research report) |
| S7 | https://arxiv.org/abs/2307.03172 | 2026-12-19 | peer-reviewed (TACL) |
| S8 | https://arxiv.org/abs/2302.00093 | 2026-12-19 | peer-reviewed (ICML 2023) |
| S9 | https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus (2025-07-18) | 2026-12-19 | vendor claim |
| S10 | https://arxiv.org/abs/2606.01435 and https://arxiv.org/html/2606.01435v2 | 2026-12-19 | preprint |
| S11 | https://help.getzep.com/retrieving-memory | 2026-12-19 | official docs |
| S12 | https://help.getzep.com/eve | 2026-12-19 | official docs |
| S13 | https://docs.letta.com/guides/agents/memory-blocks | 2026-12-19 | official docs |
| S14 | https://docs.letta.com/guides/agents/archival-memory | 2026-12-19 | official docs |
| S15 | https://docs.mem0.ai/platform/quickstart | 2026-12-19 | official docs |
| S16 | https://www.glean.com/perspectives/exploring-gleans-approach-search-planning-vs-deep-reasoning-in-ai (updated 2026-06-04) | 2026-12-19 | vendor claim |
| S17 | https://docs.contextual.ai/reference/ac-agentic-workflows | 2026-12-19 | official docs |
| S18 | https://neo4j.com/product/context-engine/ | 2026-12-19 | vendor claim |
| S20 | prototype-measurements.md | 2026-12-19 (runs dated 2026-12-05) | local note, prototype |
| S21 | unpublished working note (MemoryAgentBench, Laban et al., CodeCompass sections) | 2026-12-19 (note's sources read 2026-11-19) | local note citing peer-reviewed and preprint |
| S22 | https://www.latent.space/p/claude-code (2025-05-07) | 2026-12-19 | community report (podcast transcript) |
| S23 | https://newsletter.pragmaticengineer.com/p/building-claude-code-with-boris-cherny (2026-03-04) | 2026-12-19 | community report |
| S24 | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (2025-09-29) | 2026-12-19 | official docs / vendor engineering post |
| S25 | Web search summary of a Towards AI post on Mem0 92.5% LoCoMo; Mem0's page not opened | 2026-12-19 | community report, unverified |
| S26 | https://arxiv.org/abs/2602.05892 | 2026-12-19 | preprint |
| S27 | https://arxiv.org/abs/2607.27250 | 2026-12-19 | peer-reviewed (REALM 2026 workshop, per arXiv page) |
| S28 | https://arxiv.org/abs/2607.08716 and https://arxiv.org/html/2607.08716v1 | 2026-12-19 | preprint |
| S29 | https://arxiv.org/abs/2310.11511 | 2026-12-19 | preprint (as the arXiv page shows) |
| S30 | https://arxiv.org/html/2502.11435v1 (found by search; claims taken from the search summary, page not opened) | 2026-12-19 | community report of a peer-reviewed paper, unverified |
| S31 | https://code.claude.com/docs/en/hooks (first 100,000 of 306,233 characters) | 2026-12-19 | official docs |
| S32 | https://arxiv.org/abs/2605.17989 | 2026-12-19 | preprint (page says accepted at ICML 2026) |
| S33 | https://arxiv.org/abs/2606.04329 | 2026-12-19 | preprint |
| S34 | https://arxiv.org/abs/2503.03704 | 2026-12-19 | preprint |
