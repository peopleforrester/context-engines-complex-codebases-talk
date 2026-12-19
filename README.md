<!-- ABOUTME: Front page for the talk repository: what the context engine is, what is here, how to run it. -->
<!-- ABOUTME: Every number quoted here comes from docs/measurement.md. -->

# context-engines-complex-codebases-talk

**Context Engines for Complex Codebases: Catching the Dependency Three Levels Down**
AI Council 2027, Data Infra for AI. Proposed by Michael Forrester. Demo and materials in
progress for AI Council 2027.

Coding agents reason well and still break legacy systems, because the dependency that matters
sits several links away in a file that never mentions the thing being changed. A context
engine runs before every turn. It works out what the request is about, asks the store that can
answer it, and hands the agent a short briefing with the chain its change touches.

This repository holds the engine, the demo and the materials the talk promises. Progress is
tracked in [issue #2](https://github.com/peopleforrester/context-engines-complex-codebases-talk/issues/2).

The research is ready to read: [docs/research](docs/research/README.md).

## Where things live

This repository holds the engine, the demo and the talk materials. The proposal, the talk
outline and event logistics are kept in separate planning repositories.
