<!-- ABOUTME: A checklist for building a context engine on your own codebase. -->
<!-- ABOUTME: Each item points at the file here that shows one way to do it. -->

# Checklist

## Before any code

- [ ] Write down 40 questions people ask about the codebase, and label each one: chain, lookup,
      meaning, count or ranking, or a question with no answer in the repository.
- [ ] Answer them by hand from the source. These answers are the test.
- [ ] Run your agent on them without an engine. Keep the result as the baseline.
- [ ] Pick one real change whose dependents you can list completely and grade automatically
      ([grader.py](../src/context_engine/grader.py)).

## Ontology

- [ ] List the kinds and relations the questions need, and no others
      ([ontology.yaml](../config/ontology.yaml)).
- [ ] For each relation, name its source: the file type and the statement.
- [ ] Record the source file and line on every link.
- [ ] Remove one relation and rerun the questions. If nothing changes, leave it out.

## Extraction

- [ ] Compare the graph with a plain text sweep for the same thing. Every hit in the text that is not
      in the graph is a gap or an explained exception.
- [ ] Look for languages embedded in other languages, and for constants that repeat a layout.
- [ ] Print what could not be resolved.

## Stores and routes

- [ ] Give each question type the store that returns its complete answer ([routing.md](routing.md)).
- [ ] Start with the database you already run. Add a second when the measurement shows a gap.
- [ ] Let the briefing stay empty when nothing matches.

## Hooks

- [ ] Put the most urgent fact first and cite a file and line for each.
- [ ] Say what to do with the facts, for every kind of fact in the briefing.
- [ ] Set a token budget and a time limit for the read hook. Check what a large request loses to it.
- [ ] Route a follow-up such as "yes, do that" with the message before it.

## Writing back

- [ ] Hand the write path the briefing the agent was given, and refuse its restatements.
- [ ] Refuse a fact without a checkable citation.
- [ ] Give each sub-agent its own files and a working copy, and refuse writes outside them.
- [ ] Send the version a write started from, and keep replaced values.

## Measuring

- [ ] Give every store the same token budget.
- [ ] Score each store alone, then the engine.
- [ ] Run the change several times with and without the engine, on the models you use, worded the way
      people word it.
- [ ] Test on a change someone else designed, with its dependents listed before the first run.
- [ ] Compare with the same request plus one sentence asking for the dependents.
- [ ] Score questions written by someone who has not seen your rules, once, and report that score.
- [ ] Report the runs where the engine made no difference.
