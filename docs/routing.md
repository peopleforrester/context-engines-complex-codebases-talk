<!-- ABOUTME: Which question goes to which store, and what each store did well and badly here. -->
<!-- ABOUTME: The rules themselves are in config/routing.yaml. -->

# Routing rules

The rules are data: [config/routing.yaml](../config/routing.yaml). A rule fires when the request
names the right kind of artifact and uses one of its words. Several rules can fire, and the briefing
fills in the order below.

| Rule | Fires for | Store | Reason |
|---|---|---|---|
| `layout_change` | a change to a field or copybook | graph | Dependents are several links away in files that never name the copybook |
| `file_flow` | a program or job and its files | graph | Programs and jobs meet at a file; neither one's source names the other |
| `program_change` | a change to a program, or a question about its callers | graph | Callers of callers, menus, transactions and jobs are a walk of unknown depth |
| `chain` | how two named artifacts connect | graph | The request gives both ends and asks for the middle |
| `job_order` | what runs before or after a job | graph | Schedule conditions chain from job to job |
| `dataset_use` | a named file | graph | Programs use one name for a file and jobs another; the graph joins them |
| `count` | how many | SQL | Counting is a scan with a filter |
| `rank` | most, largest, longest | SQL | Ranking needs every row, not the closest few |
| `unused` | what nothing uses | SQL | The answer is what is missing |
| `literal` | a quoted string or an unknown code-like name | text search | An exact string needs an exact match |
| `about` | a named artifact with no other rule | graph | The request does not say what it wants to know |
| `inside` | a question about a named program, job or screen | vectors, within its files | The answer may be a detail no graph holds |
| `meaning` | a question that names no artifact | vectors | It describes behavior in words the code may not use |

A request often describes an artifact and names none: "the account master". When no name is found, the
engine compares the request with what comments, documents and CICS definitions say about each artifact,
and the five closest stand in for the name. The rules for layout changes and connections stay out of
this, because a guess must not declare what a change breaks. A request that names a product the
repository never mentions, such as Kafka, gets no briefing.

Try a request and see its route:

```bash
uv run context-engine brief "Which jobs run after INTCALC?"
```

## What each store does well and badly

The figures are shares of the needed items found, from [the measurement](measurement.md).

**Graph.** Full marks on counts and rankings too, because those run as Cypher here. It finds nothing
for a question that describes behavior. It also needs extraction work first: a missing link gives a
confident, incomplete answer. See [learnings](learnings.md).

**SQL.** The recursive queries return the same rows as the Cypher, which
`tests/integration/test_stores.py` checks, and run as fast at this size. The difference is in the
writing: the layout query takes 18 lines of Cypher and 29 of SQL. For a graph that fits in a few
tables, a team with Postgres can run this whole design without a graph database.

**Text search.** The best tool for an exact string, and wrong for a dependent that never contains the
string. It always returns something, so it cannot say that the repository has no answer.

**Vectors.** Found every described behavior, and the fewest dependency chains: a sort card full of
numbers reads like every other sort card.

## Where the rules stop working

On 40 questions by a writer who had not seen the rules, the briefings held 51% of the needed names, against
47% for text search. Three weak spots remain: a single fact the graph does not hold, such as a literal in a
program; a question that counts something the count query does not cover; and a question the repository
cannot answer, which now usually gets a briefing anyway. See
[the measurement](measurement.md#held-out-questions).

## Adapting the rules

1. Collect 40 real requests and label the question type of each.
2. Write one rule per type, with the store that can return the complete answer.
3. Have someone who has not seen the rules write 30 more, and score those once.
4. Set `minimum_score` from a separate set of questions, never the reported ones.
5. Read the hook log for requests that matched no rule and for briefings nobody used.
