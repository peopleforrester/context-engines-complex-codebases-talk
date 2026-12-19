<!-- ABOUTME: Measurements from the two-hook graph memory prototype of 2026-12-05, the engine's starting point. -->
<!-- ABOUTME: Local runs by the author, five sessions on one store; a prototype record, not a benchmark. -->

# Prototype measurements, 2026-12-05

The context engine in this repository started as two Claude Code hooks. `UserPromptSubmit`
read a graph memory before each prompt, and `Stop` wrote facts after each turn. This page
records what that prototype measured. Figures for the engine in this repository are in
`docs/measurement.md` and come from different runs.

Environment: Python 3.12, `relate-db` 1.5.0, `fastembed` 0.9.1 with `BAAI/bge-small-en-v1.5`,
Claude Code 2.1.337, extraction by Claude Haiku.

| Session | Prompt | Answer |
|---|---|---|
| 1 | nightly-reconcile reads billing-db; the data team owns billing-db | acknowledged |
| 2 | Priya is on call for the data team; billing-api deploys moved to the platform team | acknowledged |
| 3 | "The nightly-reconcile job just failed. Who should I page?" | Priya, with the chain that leads to her |
| 4 | Marco took over the data team on-call from Priya | acknowledged; one fact superseded |
| 5 | the session 3 question again | Marco |
| control | the session 3 question without hooks | "I don't know who owns nightly-reconcile" |

| Measured | Value |
|---|---|
| Read hook, warm | 0.6 to 1.4 s (first call 4.5 s, model load) |
| Stop hook | 2.8 to 4.9 s |
| Extraction cost per turn | $0.00034 to $0.00061 |
| Extraction with Claude Code's full system prompt kept | about 26,000 tokens and $0.003 per turn |

## Two failures in the first live run

1. **Echo.** A question session only restated the injected facts. The `Stop` hook saved the
   restatement as new facts, which superseded the originals and moved their provenance to a
   session that had learned nothing.
2. **Slot drift.** One fact landed in two slots, `nightly-reconcile.data-source` and
   `nightly-reconcile.dependencies`, so a later change could not supersede it.

The fix for both: the read hook hands the injected facts to the write hook, extraction reuses
known slots, and the store refuses a write that repeats the current fact.
