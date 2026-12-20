<!-- ABOUTME: Every query the engine runs, what it answers and where its Cypher and SQL live. -->
<!-- ABOUTME: A test checks that this list covers every file under queries/. -->

# Queries

Each path has a Cypher file under [queries/cypher](../queries/cypher) and, where the question can be
asked of tables, a SQL twin under [queries/sql](../queries/sql). Integration tests compare the rows.

## Both languages

| Query | Answers |
|---|---|
| `layout_impact` | Which places name a byte position that a layout change moves |
| `reshaped_layouts` | Which second copybook must keep matching a sort's output |
| `field_moves` | Which fields receive a field's value, and how long they are |
| `copybook_users` | Which programs include a copybook |
| `program_impact` | Which callers, menus, transactions, steps and jobs reach a program |
| `dataset_use` | Which programs and steps read, write, define or copy a file |
| `file_flow` | For each file a program or job uses, who else reads or writes it |
| `job_order` | Which jobs run before and after a job, and in which schedule |
| `path_between` | The shortest chain between two artifacts |
| `about` | One artifact and its direct links |
| `count_by_kind` | How many artifacts of one kind exist |
| `rank_by_links` | Which artifacts have the most links of one type |
| `rank_by_size` | Which artifacts have the most lines |
| `unused` | Which artifacts nothing links to |
| `schema` | Constraints, tables and indexes |

## Cypher only: facts and working copies

| Query | Does |
|---|---|
| `lane_pull` | Returns the artifacts an agent owns, their neighbors, links and current facts |
| `push_fact` | Writes a checked fact if its slot has not changed since the pull |
| `facts_about` | Returns current facts on the given artifacts |
| `fact_history` | Returns every value a slot has held |
| `neighborhood` | Returns everything within three links; used only to measure a graph without an ontology |

## SQL only: search

| Query | Does |
|---|---|
| `search_literal` | Finds lines that contain an exact string |
| `search_words` | Ranks passages with BM25 |
| `search_meaning` | Ranks passages by vector distance |
| `search_inside` | Ranks the passages of the named artifacts by vector distance |
| `resolve` | Finds artifacts whose description is closest to the request |
| `unknown_words` | Says which words occur nowhere in the repository |
| `fields_at` | Names the fields that overlap a byte range |
| `lexicon` | Lists every name a request might mention |

## The demo's question in both languages

[layout_impact.cypher](../queries/cypher/layout_impact.cypher) and
[layout_impact.sql](../queries/sql/layout_impact.sql) start at a copybook, find the datasets whose
records it lays out, follow copies of those datasets that keep the record as it is, and return every
step or program that names a byte at or after the change.
