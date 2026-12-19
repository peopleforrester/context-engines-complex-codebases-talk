# context-engines-complex-codebases-talk

Talk repo for Context Engines for Complex Codebases: Catching the Dependency Three Levels Down (AI Council 2027, Data Infra for AI). It holds the context engine demo on a legacy codebase: ontology, dependency graph, routed stores and per-sub-agent working copies, with the routing rules, schema, Cypher and SQL, checklist and measurement the talk promises.

Temp and scratch files go in this repo's git-ignored `tmp/`.

Stack: python (conventions: ~/.claude/rules/languages/python.md, loaded when matching files are present)

## Where things live

The talk's records are in `talks-knowledge` (abstract, outline, research originals),
`conference-management` (event state, id `ai-council-2027`) and `conference-knowledge` (venue
research). They are read-only from here; requests go to them as `agent-task` issues.

This repository is public and reviewers read it. Only public or synthetic code and data.
`tests/unit/test_public_hygiene.py` blocks machine paths, private notes and secrets.
