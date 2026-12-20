<!-- ABOUTME: How the context engine is put together: the read path, the write path and the stores. -->
<!-- ABOUTME: Each part names the file that implements it. -->

# Architecture

```mermaid
flowchart LR
    P[Prompt] --> R[Router<br/>config/routing.yaml]
    R -->|chains| G[(Neo4j<br/>dependency graph)]
    R -->|counts, rankings| S[(Postgres<br/>tables)]
    R -->|exact strings| T[(Postgres<br/>text search)]
    R -->|described behavior| V[(Postgres<br/>vectors)]
    G & S & T & V --> B[Briefing<br/>3,200 tokens,<br/>more for several changes]
    B --> A[Agent turn]
    A --> X[Fact extraction<br/>small model]
    X --> W[Working copy<br/>in memory]
    W --> C{Checks}
    C -->|pass| G
    C -->|fail| L[Logged refusal]
```

## Loading

`context-engine load` fetches CardDemo at a pinned commit and extracts it once
(`src/context_engine/extract/`). It reads COBOL, copybooks, JCL, CICS definitions, screen maps,
Db2 table definitions and the scheduler export. It computes the byte position of every copybook
field, then records each place where a byte position is written as a number: a sort key, an index
definition, a hand-written record, a job kept in COBOL strings.

The same extraction fills both databases, so any difference between them in the measurements comes
from the queries and not from the data. Names that a program builds at run time cannot be resolved
from source; the loader prints how many it left out.

## Read path, before each prompt

1. The `UserPromptSubmit` hook passes the prompt and the last six messages to the router
   (`src/context_engine/router.py`).
2. The router finds names of known artifacts in the text and tests each rule in
   `config/routing.yaml`. No model is involved, so a request always takes the same route. A short
   follow-up such as "yes, do that" is routed with the latest earlier message that names an artifact.
3. The engine (`src/context_engine/engine.py`) runs the queries of each matching rule and writes a
   briefing: one fact per line, each with its file and line number, most urgent first, cut at the
   token budget.
4. Claude Code adds the briefing to the prompt. When no rule matches, nothing is added.

## Write path, after each turn

1. The `Stop` hook sends the agent's last message to a small model, which returns candidate facts in
   a fixed format (`src/context_engine/turn.py`).
2. The hook pulls a working copy of the artifacts the turn named into an in-memory Relate database
   (`src/context_engine/workingcopy.py`).
3. Every candidate passes five checks or is refused (`src/context_engine/facts.py`).
4. Facts that pass are pushed to the central graph. A push states the version it started from, and
   the database accepts it only if nobody changed that fact in the meantime.

| Check | Refuses |
|---|---|
| ontology | an unknown artifact, or an attribute that does not describe its kind |
| lane | a fact about an artifact this agent may read and does not own |
| repeat | the value the fact already has |
| echo | a restatement of the briefing the agent was given this turn |
| evidence | a citation whose file or line is missing, or shares no term with the claim |

A replaced fact keeps its place in the history, linked by `SUPERSEDES`.

## Working copies for sub-agents

`context-engine lanes` splits one change among sub-agents (`src/context_engine/lanes.py`). The graph
decides the split: each dependent file has one owner, and files that can only be right together
share an owner. Each sub-agent gets its own in-memory copy with the artifacts it owns plus a ring of
read-only neighbors. The same Cypher files run on the central database and on the copy.

The hooks give sub-agents the same treatment: `SubagentStart` briefs, `SubagentStop` records. Claude
Code does not tell the start hook what the sub-agent was asked, so that briefing is the one written
for the parent's request.
