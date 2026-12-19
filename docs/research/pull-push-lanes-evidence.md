---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Research for the context engine paper (`design-outline.md`), one of four parts. -->
<!-- ABOUTME: Every source was read 2026-12-19; each claim carries its evidence label. -->

# Part 3: the pull, work, push-or-drop pattern, validated and stress-tested

Research for the author's thesis: a central Neo4j database as the fleet's shared memory, and one
fresh Relate store per sub-agent, filled by a scoped `relate pull`, worked on locally, then
pushed back or dropped. Written 2026-12-19. Every web source was opened on 2026-12-19 unless a
line says otherwise. Corpus notes were read on 2026-12-19 and are cited by path; a claim they
carry keeps their own label.

Labels: **[peer-reviewed]**, **[preprint]**, **[vendor]** (a company about its own product or a
competitor), **[docs]** (official documentation), **[community]**, **[local measurement]**,
**[reasoning]** (this note's own inference; no source makes it). Source keys (P1 and so on) lead
to the Sources list.

The author's corrections of 2026-12-19 are applied throughout. Disjoint lanes are the pattern: each
sub-agent writes a distinct subgraph, so two agents never write the same nodes, and push policies
cover the rest. Deletes and changes outside the push go through the sub-agent's reconciliation
step as Cypher against the central database, and the preferred model is additive or supersession
(close a fact with a timestamp, keep the history). Neither is listed below as a limit.

## Verdict

The pattern is optimistic concurrency control (Kung and
Robinson's private read phase, validation, write phase) applied to agent memory, with the
agent's lane as its private workspace, and the database literature, the 2026 agent-memory
preprints and the branch-per-agent products (Dolt, Neon, lakeFS, pgEdge, Turso AgentFS, Letta)
all converge on the same shape of isolate, review, then publish or discard. Disjoint lanes plus
additive or superseding writes make pushes from different agents commute, which is the property
CRDTs buy with more machinery, and Relate's push is idempotent, keyed and dry-runnable, so a
reviewable write-back exists today. The strains are not in conflicting writes to the same node;
they sit at the lane edges: read-only context pulled beside a lane can be pushed back stale, new
entities created in two lanes can collide or duplicate, a cross-lane invariant can break with no
node written twice (write skew), long runs act on stale context, and the pull scope is fixed at
the start. Each has a fix that is either a Relate flag already shipped or a small orchestrator
convention, listed beside it below.

## What holds up

### 1. The pattern is optimistic concurrency, a well-founded model

- Kung and Robinson (ACM TODS, 1981) define optimistic concurrency as a read phase that writes to
  private local copies, a validation phase, and a write phase that makes the copies global only
  if validation passes; on failure the transaction is backed up and restarted (P1)
  **[peer-reviewed]**, read through the search summary of the paper and its hosted PDFs.
- Mapping **[reasoning]**: pull is the read phase into a private copy, the agent's work is the
  rest of the read phase, the dry-run plan plus the orchestrator's checks are validation, and
  push is the write phase. Drop is the restart. The design inherits OCC's known profile: cheap
  when conflicts are rare, which is what disjoint lanes arrange.
- Snapshot isolation (Berenson et al., SIGMOD 1995) gives each transaction a snapshot and uses
  first-committer-wins to stop dirty writes (P2) **[peer-reviewed]**. A pull is a snapshot of the
  lane; Relate's `--updated-at` flag is a per-row first-committer-wins check (a strictly newer
  remote row is skipped and counted `remoteNewer`) (P10) **[docs]**.

### 2. Isolation: a bad run is dropped, not merged

- Relate: a `:memory:` store is gone when the process ends; `relate clone` copies a store so "A
  clone before an agent writes turns a mistake into a file copy" (P11) **[docs]**, verified
  against 1.7.0, last updated 2026-12-16.
- The Berkeley agent-first data systems paper (Liu et al., arXiv 2509.00997, revised 2025-12-06)
  names "agentic speculation" as the workload data systems must serve (P3) **[preprint]**. Its
  section 6.2, on branched updates, calls for isolated branches, reconciling forks with the
  mainline, and fast rollback of failed branches; that section was read only through DoltHub's
  summary (P4) **[vendor]** summarizing a **[preprint]**.
- BranchBench (Ang et al., arXiv 2604.17180, 2026-04-19) frames agent work as fork, speculative
  change, evaluate, and finds "no current system supports the representative workloads at scale"
  among Neon, DoltgreSQL, Tiger Data and Xata (P5) **[preprint]**.
- Andy Pavlo's 2025 retrospective: "branching allows agents to test database changes quickly
  without affecting production applications" (P6) **[community]** (a CMU professor's blog).
- lakeFS's hooks act as "quality gates in a write-audit-publish promotion workflow", and "if any
  fails the operation such as a merge into `main` is blocked" (P7) **[docs]**. This is the
  closest named prior art for push-or-drop with a gate.

### 3. Least privilege: the agent sees only its lane

- Pavlo: "nobody should trust an application with unfettered database access, whether it is via
  MCP or the system's regular API", and restricting accounts "is especially important with
  unmonitored agents" (P6) **[community]**.
- Relate pull takes its scope from the Cypher in `--query`; there is no other scoping flag (P9)
  **[docs]**. The pulled store can then be opened `--read-only`, where "relate never writes it",
  and a write fails with exit code 6 before anything changes (P11) **[docs]**. The docs index
  shows every MCP config block opening the store `--read-only` (P12) **[docs]**.
- Small Aura tiers: SSO, RBAC and fine-grained access are listed for
  Business Critical and Virtual Dedicated Cloud only, not Free or Professional
  (an unpublished working note, its T1, Neo4j pricing)
  **[docs]**. Neo4j's sub-graph access control, which limits reads "to specific combinations of
  labels, relationship types, and properties", is an Enterprise Edition feature (P13) **[docs]**.
- Consequence **[reasoning]**: on a tier with no fine-grained roles, the pull is the only
  least-privilege boundary available, and it holds only if the orchestrator holds the central
  credentials file and the agent never does. The agent gets a store and no connection.
- One leak at the edge: a live run of Relate 1.2.0 found pull copied every constraint on the
  remote, not only those for the pulled labels
  (an unpublished working note, its L30)
  **[local measurement]**. Label and property names outside the lane reach the agent; data does
  not.

### 4. Local query cost and latency

- Measured in an earlier local run: the Relate 1.2.0 Linux binary ran `RETURN 1` in 6.4 to 7.8 ms of CPU
  time and a read-only `MATCH` on a tiny file in 7.6 to 9.1 ms, per process invocation, peak RSS
  about 21 MB (an unpublished working note,
  its S19) **[local measurement]**, six nodes only.
- Neo4j's claims: "sub-millisecond reads in memory" and "millisecond startup"
  (an unpublished working note, R1, R2) **[vendor]**; no
  benchmark accompanied them.
- Not measured: a pulled lane of realistic size, and a round trip to Aura for comparison. Relate
  was not installed on this host on 2026-12-19, so no new measurement was run. Treat the latency
  benefit as plausible and unquantified.
- Agent-mode output caps rows at 100 with an in-band truncation marker (an unpublished working note,
  R6) **[docs]**, which bounds token cost per query; that is a context-cost benefit beside the
  latency one.

### 5. Offline and sandboxed operation

- Relate's capability catalog names this exact problem: "Work on a slice of a Neo4j or Aura graph
  locally, offline or in a test, and copy changes back when they are ready", and says only `pull`
  and `push` reach the network (an unpublished working note, L10) **[docs]**.
- A "Run relate in a sandbox" guide covers Claude Code's sandbox through Docker, with hosts to
  allow and usage metrics off (P12) **[docs]**.
- Turso's AgentFS is the closest shipping analogue outside graphs: a read-only host base layer and
  "a SQLite-backed AgentFS database as a writable delta layer", one delta per session (P14)
  **[vendor]**, Pekka Enberg, 2025-12-31.

### 6. Reviewable write-back

- `relate push --dry-run` prints each entity's statement shape and ends "nothing was sent";
  `--json` gives per-entity `created`, `updated`, `skipped` (split into `unkeyed`, `policy`,
  `remoteNewer`, `dangling`), `mergeKey` and `policy` (P10) **[docs]**, verified 1.7.0.
- "the same push twice lands the same remote state" under `add` and `skip`
  (an unpublished working note, L2, L6) **[docs]**. A retried push after a
  partial failure is safe.
- Relate's diffable-memory guide commits a store whose JSON checkpoint makes a session's writes
  "show up in `git diff` as added and removed nodes and relationships", so "A bad fact is then
  caught in review, before it is merged" (P15) **[docs]**, verified 1.7.0, 2026-12-08.
- Dolt: "A branch gives the agent a private workspace", and "Diffs reveal exactly what changed"
  (P16) **[vendor]**. Dolt's merge docs show the review machinery a mature system needs: a
  conflicts table per table with base, ours and theirs values, schema conflicts that stop the
  merge, and constraint violations surfaced for repair (P17) **[docs]**.

### 7. Additive and superseding writes make disjoint lanes commute

- Relate's own memory-modeling guide: "Nothing is ever deleted: a correction closes the old fact
  and links it from the new one", with `SUPERSEDES`, valid time and record time, and a `FROM`
  link to the episode as "Provenance: the evidence for the fact" (P18) **[docs]**, verified 1.7.0.
  The author's preferred model is Relate's documented one.
- CRDTs guarantee convergence when updates commute (Shapiro et al., SSS 2011) (P19)
  **[peer-reviewed]**, read through the search summary and the paper's listing.
- Transfer **[reasoning]**: keyed `MERGE ... SET +=` from lanes with disjoint key sets
  commutes, because no two pushes touch the same row; with additive or superseding writes the
  remote only grows, as a grow-only set does under union. The pattern gets CRDT-like
  order-independence from the lane discipline instead of from a merge algebra.
- StateFuse (Volkov, Li and Luo, arXiv 2607.05844, 2026-07-07) argues memory should keep
  conflicting observations visible rather than overwrite them, and reports no accuracy gain but
  safer abstention and auditable correction (P20) **[preprint]**. Supersession with history is
  the same contract.

### 8. Others shipping the same shape

| Who | Shape | Merge back | Source |
|---|---|---|---|
| Dolt | Branch per agent, diff, merge | Yes, row-level conflicts table | P16, P17 **[vendor]**, **[docs]** |
| Neon | Copy-on-write branches; Replit checkpoints branch Neon at the checkpoint timestamp | Search summary only; not confirmed on a page read | P21 **[vendor]**, search summary |
| lakeFS | Branch, audit hook, merge or drop | Yes, gated by pre-merge hooks | P7 **[docs]** |
| pgEdge Starfleet | Copy-on-write Postgres branch per coding agent | No database merge; migrations carry schema back | Search summary of a New Stack article; the page returned 403 |
| Turso AgentFS | Read-only base plus per-session SQLite delta | Not stated on the page read | P14 **[vendor]** |
| Letta shared memory | Git repo; "the agent must commit and push its changes" | Fast-forward sync; conflicts not described | P22 **[vendor]** |
| Zeta-Lite | In-browser SQL with fork, merge, rebase, aimed at agent memory | Yes | P23 **[preprint]** |

No source found ships a scoped subgraph pull from a central graph database into a per-agent
embedded graph and back. Searched: "per-agent database branch merge back agent memory subgraph
pull push local graph agent 2026", and unpublished working notes above. The closest graph prior art is
TerminusDB's git-style push and pull (an unpublished working note, L23).

## Where it strains, and the fix for each

### S1. Read-only context pushed back stale (the halo problem)

A lane rarely stands alone: a pantheon agent needs its linked figures, a studio agent its
credited works. That context is pulled beside the lane.
- Push scope defaults to the whole store, and `add` updates an existing remote row with `SET +=`
  (P10) **[docs]**. A whole-store push therefore writes the agent's copy of every context node
  back over the remote **[reasoning]**. If another lane updated that node after this pull, the
  stale copy silently reverts it. No node was "written twice" by intent; the push did it.
- **Fix, shipped:** scope the push to the lane with `--labels`, `--types` or `--query`, or set a
  per-label policy such as `Figure=skip` so context nodes are matched but never updated (P10)
  **[docs]**. Relationships whose far endpoint is out of scope are counted `dangling` and not sent
  (an unpublished working note, L2), so cross-lane links need the endpoint in
  scope under `skip`. The showcase plans already push "only links that start at its own"
  property or studio (an unpublished working note) **[reasoning]** on that note.

### S2. New entities created in two lanes

Disjoint lanes cover nodes that exist at pull time. A node an agent creates has no owner yet.
- Push merges on keys from the local store's uniqueness constraints, and "A label with no key is
  skipped, never guessed" (an unpublished working note, L2) **[docs]**. Two
  agents that each create the same real-world entity under a random id push two nodes; under a
  natural key they converge on one node, and the second push's `SET +=` wins on shared properties
  **[reasoning]**.
- Push does not create constraints on the remote and "does not compare the remote's constraints
  with the local ones" (P10) **[docs]**; a local lab run saw a remote with no matching constraint
  (L30 above) **[local measurement]**.
- **Fix:** create every merge-key constraint on the central database first (the showcase plan's
  step 1 already does), use natural or deterministic keys for entities any lane may mint, and
  give each lane a namespace for the rest. Entity resolution across lanes then belongs to the
  reconciliation step. Relate 1.6.0 also copies uniqueness constraints when pulling from a Neo4j
  5.x source, so the local store refuses duplicate keys and push plans real merge keys (P8,
  v1.6.0 notes) **[docs]**.

### S3. Cross-lane invariants: write skew with no shared node

- Berenson et al. define write skew (A5B): T1 reads x and y, T2 reads x and y, writes x and
  commits, then T1 writes y; "If there were a constraint between x and y, it might be violated",
  and write skew "obviously can occur in a Snapshot Isolation history" (P2) **[peer-reviewed]**,
  read in the paper's text on 2026-12-19.
- Transfer **[reasoning]**: disjoint write sets are exactly the case snapshot isolation lets
  through. Two lanes that each read the other's context (S1) and each decide on it can jointly
  break a rule neither broke alone, for example two grading agents that each assume the other
  graded a shared study.
- Khan's TLA+ work names "stale-generation" among four anomalies it calls "structural analogues
  of classical isolation anomalies" for read-generate-write agents (P24) **[preprint]**.
- **Fix:** keep cross-lane invariants out of lanes. Either enforce them as central constraints,
  or check them in the reconciliation step after all lanes push, which is the serial validation
  Kung and Robinson describe (P1). Lane design should make the invariant local to one lane where
  possible.

### S4. Stale pulls on long runs

- The 2026 position paper on concurrency control: long inference times make stale reads and lost
  updates more likely (Yang et al., arXiv 2608.18092) (P25) **[preprint]**.
- Governed Shared Memory names "stale propagation" as one of four fleet-memory failure modes and
  proposes "temporal supersession" among the fixes, implemented in a production service (Margalit
  et al., arXiv 2606.24535) (P26) **[preprint]**.
- Relate pull writes only into an empty store, so a lane cannot be refreshed in place (P9)
  **[docs]**.
- **Fix, shipped and conventional:** stamp an `updatedAt` on every write centrally and locally,
  push with `--updated-at updatedAt` so a strictly newer remote row is skipped and counted
  `remoteNewer` (P10) **[docs]**, and treat a non-zero `remoteNewer` in the dry-run JSON as a
  signal to re-pull before any push. Bound run length per lane. On Business Critical, Neo4j CDC
  could tell the orchestrator a lane changed since the pull (CDC is listed for Enterprise and
  AuraDB Business Critical only, an unpublished working note, row 150) **[docs]**.
  A working note lab found a UTC zoned datetime failed push in 1.2.0; the 1.5.0 release notes say
  push "now succeeds against Neo4j/Aura with datetime values" (#1072) (P8) **[docs]**, not
  re-verified live.

### S5. The pull scope is fixed at the start

An agent that needs data outside its lane mid-run has no in-place way to get it.
- **Fix, three options [reasoning]:** (a) pull a lane plus a read-only halo of one or two hops,
  pushed under `skip` (S1); (b) give the agent a request tool that the orchestrator answers by
  running an approved read on the central database and returning rows, which the agent may write
  into its store; (c) push what it has, drop the store, re-pull a wider scope into a fresh store.
  Count out-of-lane requests per task type; a high rate means the lane boundary is drawn in the
  wrong place.
- S-Bus reports that agents over-report which shards they used by 32% to 49% (Khan, arXiv
  2605.17076, via an unpublished working note, [49]) **[preprint]**.
  So the read set should be the orchestrator's record of the pull query, not the agent's own
  account.
- Counter-evidence to state honestly: STORM (Liu et al., arXiv 2605.20563) found that per-agent
  git worktrees "defer conflict resolution to a post-hoc merge step", and write-time validation
  beat them by +18.7 on Commit0-Lite (P27) **[preprint]**. That result is for agents editing one
  shared codebase, where lanes are not disjoint. It supports drawing disjoint lanes carefully; it
  is the failure case of isolation when they cannot be drawn.

### S6. Pull cost is a full copy, not copy-on-write

- BranchBench's central finding: systems that branch fast lose read speed as branches deepen,
  and systems with fast data operations pay heavily to create and switch branches; Neon hit a
  20-active-branch limit and finished 33 of 1,000 steps of an MCTS workload (P5, P28)
  **[preprint]**, **[community]** for the lab blog.
- Transfer **[reasoning]**: Relate sits at the fast-local-reads end. Creating a lane costs a
  network pull plus full materialization in RAM ("The working set must fit in memory",
  an unpublished working note, R7). Many small lanes are cheap; one huge lane is not. Lane
  size is a design parameter to measure. No pull timing for a realistic lane was
  found or run.

### S7. Provenance is not written by push

- Push sends current state with no writer identity
  (an unpublished working note, conflict section) **[docs]**.
- Governed Shared Memory names "provenance collapse" as a failure mode and reports reconstructing
  "100% of depth-four derivation chains with correct writer identity" once provenance is tracked
  (P26) **[preprint]**. MemTX: "Each record carries evidence, permissions, provenance, and
  validity" (P29) **[preprint]**. "The Misattribution Gap" found attribution tools blamed the
  model in all 64 documented poisoning failures (via a working note, [53]) **[preprint]**.
- **Fix [reasoning]:** the orchestrator creates a `:Run` node per lane before the pull and the
  agent links every write to it (or sets `runId`, `agent`, `pulledAt`); Relate's bi-temporal model
  already links facts `FROM` episodes (P18). Push then carries provenance as ordinary properties
  and relationships, and a bad run's writes can be found and superseded centrally.

### S8. Review of pushes at scale

- A human cannot read a diff from every lane of a large fleet **[reasoning]**.
- **Fix:** an automated gate on the dry-run JSON, in the manner of lakeFS's pre-merge hooks
  (P7): auto-approve when every write is inside the lane's keys, `remoteNewer` and
  `incomparableWarnings` are zero, and counts are within expected bounds; send the rest to a
  person. MemTX's "a memory write is not a belief commit" (P29) and the CRT middleware's
  abstention on near-ties (Jlassi et al., arXiv 2611.41382) (P30) **[preprint]** both support
  gating each write before it lands.

### S9. One writer per store, and concurrent readers

- Relate 1.6.0: "a native directory store admits one writer plus read-only readers, while a
  `.rl` bundle admits one process at a time" (P8) **[docs]**. One agent per store matches the
  pattern; an orchestrator or reviewer that must read the store while the agent writes needs a
  directory store, not a `.rl` file **[reasoning]**. Push itself opens the store as a writer, a
  dry run included (an unpublished working note, L2), so the agent must stop
  writing before its push.

## Open questions

- Pull and push timings for a realistic lane (thousands to tens of thousands of nodes) against
  Aura, and the break-even lane size against querying Aura directly. Not measured.
- Whether the 1.5.0 datetime fix holds against Aura in a live push. The pull and push reference
  pages say their behavior is described "from relate's CLI specification ... not from a run", and
  no Neo4j server was available to the docs checks (P9, P10).
- Whether pull still copies every remote constraint in 1.7.0, or only those for pulled labels.
  A working note observation is from 1.2.0.
- Which Aura tiers allow a custom read-only role for the out-of-lane request tool (S5 b). The
  working note's tier table says RBAC is Business Critical and up; an Aura changelog seen only in search
  results mentions predefined roles on Professional. Not settled.
- How often agents in real tasks need out-of-lane data; no measurement exists.
- A cross-lane invariant catalog for each showcase dataset, to test S3 in a demo.

## Sources

All read 2026-12-19.

- **P1** Kung and Robinson, "On Optimistic Methods for Concurrency Control", ACM TODS 6(2), 1981; read through search results listing the paper and hosted copies, e.g. https://www.eecs.harvard.edu/~htk/publication/1981-tods-kung-robinson.pdf (the ACM page returned 403)
- **P2** Berenson, Bernstein, Gray, Melton, O'Neil and O'Neil, "A Critique of ANSI SQL Isolation Levels", SIGMOD 1995: https://arxiv.org/abs/cs/0701157 and its PDF text (A5B Write Skew, first-committer-wins)
- **P3** Liu et al., "Supporting Our AI Overlords: Redesigning Data Systems to be Agent-First", arXiv 2509.00997: https://arxiv.org/abs/2509.00997
- **P4** DoltHub blog, Tim Sehn, "Agents Need Branches: UC Berkeley CS Edition", 2025-09-24: https://www.dolthub.com/blog/2025-09-24-berkeley-cs-agents-need-branches/
- **P5** Ang et al., "BranchBench: Aligning Database Branching with Agentic Demands", arXiv 2604.17180: https://arxiv.org/abs/2604.17180
- **P6** Andy Pavlo, "Databases in 2025: A Year in Review", CMU blog: https://www.cs.cmu.edu/~pavlo/blog/2026/01/2025-databases-retrospective.html
- **P7** lakeFS docs, hooks: https://docs.lakefs.io/guides/hooks/
- **P8** Relate release notes v1.3.0 to v1.7.0, via `gh api repos/relatedb/relate/releases`: https://github.com/relatedb/relate/releases (latest v1.7.0, 2026-12-15; latest commit 8a52250, 2026-12-18)
- **P9** Relate `pull` reference, verified 1.7.0, last updated 2026-11-25: https://relatedb.ai/docs/reference/cli/pull.md
- **P10** Relate `push` reference, verified 1.7.0, last updated 2026-11-17: https://relatedb.ai/docs/reference/cli/push.md
- **P11** Relate "Keep an agent safe", verified 1.7.0, last updated 2026-12-16: https://relatedb.ai/docs/guides/agents/agent-safety.md
- **P12** Relate docs index: https://relatedb.ai/docs/llms.txt
- **P13** Neo4j Operations Manual, authentication and authorization: https://neo4j.com/docs/operations-manual/current/authentication-authorization/
- **P14** Turso blog, Pekka Enberg, AgentFS overlay, 2025-12-31: https://turso.tech/blog/agentfs-overlay
- **P15** Relate "Keep a diffable memory in the repo", verified 1.7.0, 2026-12-08: https://relatedb.ai/docs/guides/agents/diffable-memory.md
- **P16** DoltHub blog, Eric Richardson, "Agentic Systems Need Version Control: An Example", 2025-10-31: https://www.dolthub.com/blog/2025-10-31-agentic-systems-need-version-control/
- **P17** Dolt docs, merges: https://www.dolthub.com/docs/sql-reference/version-control/merges
- **P18** Relate "Model agent memory", verified 1.7.0, last updated 2026-11-25: https://relatedb.ai/docs/guides/agents/model-agent-memory.md
- **P19** Shapiro, Preguiça, Baquero and Zawirski, "Conflict-free Replicated Data Types", SSS 2011: https://link.springer.com/doi/10.1007/978-3-642-24550-3_29 (read through the search summary; the HAL page returned 403)
- **P20** Volkov, Li and Luo, "StateFuse", arXiv 2607.05844: https://arxiv.org/abs/2607.05844 and https://huggingface.co/papers/2607.05844.md
- **P21** Neon, "Branching for agents" (last updated 2026-02-17): https://neon.com/branching/branching-for-agents ; Replit and Neon checkpoint claim from a search summary of https://neon.com/blog/replit-app-history-powered-by-neon-branches (not opened)
- **P22** Letta docs, shared memory: https://docs.letta.com/concepts/shared-memory
- **P23** Gene Zhang, "Zeta-Lite", arXiv 2609.01818: https://arxiv.org/abs/2609.01818
- **P24** Sajjad Khan, "Verified Detection and Prevention of Concurrency Anomalies in Multi-Agent LLM Systems", arXiv 2606.17182: https://arxiv.org/abs/2606.17182
- **P25** Yang et al., "Position: Multi-Agent Systems Should Prioritize Concurrency Control", arXiv 2608.18092: https://arxiv.org/abs/2608.18092
- **P26** Margalit et al., "Governed Shared Memory for Multi-Agent LLM Systems", arXiv 2606.24535: https://arxiv.org/abs/2606.24535
- **P27** Liu et al., "Multi-agent Collaboration with State Management" (STORM), arXiv 2605.20563: https://arxiv.org/abs/2605.20563
- **P28** Columbia DAPLab blog, Ang, Kaffes and Wu, "Branchable Databases Aren't Ready for Agentic Workloads", 2026-05-26: https://daplab.cs.columbia.edu/general/2026/05/26/branchable-databases-arent-ready-for-agentic-workloads.html
- **P29** Li et al., "MemTX: Transactional Belief Commit for Stateful Agent Memory", arXiv 2607.23929: https://arxiv.org/abs/2607.23929
- **P30** Jlassi, Hasan and Chehab, "Deterministic Conflict Resolution for Shared Memory in Multi-Agent LLM Systems", arXiv 2611.41382: https://arxiv.org/abs/2611.41382
- Searched without a source to cite: "per-agent database branch merge back agent memory subgraph pull push local graph agent 2026" (no subgraph pull and push product found); TerminusDB patch conflict semantics (page read, P-less: https://terminusdb.com/docs/json-diff-and-patch says a conflicting Insert/Delete patch "fails and nothing is written", and does not state the SwapValue case); OWASP LLM06 Excessive Agency (403); The New Stack on pgEdge and on lakeFS agent sandboxes (403).
