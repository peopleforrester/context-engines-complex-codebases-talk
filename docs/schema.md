<!-- ABOUTME: The ontology and the two database schemas, as loaded from CardDemo. -->
<!-- ABOUTME: The source of truth is config/ontology.yaml and the schema files under queries/. -->

# Schema

The ontology lists what kinds of things exist, how they may relate, and what an agent may record
about them. Loading, routing and the fact checks all read
[config/ontology.yaml](../config/ontology.yaml), so a word has one meaning across the system. The
loader refuses a link the ontology does not allow.

Counts are for CardDemo at the pinned commit. They include names that are used and have no source
in the repository, such as system programs.

## Kinds

| Kind | What it is | Count |
|---|---|---|
| `Field` | A data item with a byte position inside a copybook | 5,824 |
| `Step` | One step of a job or procedure | 174 |
| `Copybook` | A shared record or constant declaration | 73 |
| `Program` | A COBOL program, online or batch | 70 |
| `Dataset` | A file: VSAM cluster, index or sequential dataset | 61 |
| `Job` | A JCL job | 55 |
| `Transaction` | A CICS transaction code | 30 |
| `Mapset` | A screen definition | 21 |
| `Procedure` | A cataloged JCL procedure | 6 |
| `Table` | A Db2 table | 3 |

## Relations

| Relation | From, to | Count |
|---|---|---|
| `HAS_FIELD` | Copybook to Field | 5,824 |
| `MOVES_TO` | Field to Field, when a program moves one into the other | 592 |
| `COPIES` | Program to Copybook | 313 |
| `HAS_STEP` | Job or Procedure to Step | 174 |
| `READS` | Program or Step to Dataset | 125 |
| `WRITES` | Program or Step to Dataset | 80 |
| `HARDCODES` | Step or Program to Dataset, with the byte range it names | 59 |
| `RUNS` | Step to Program or Procedure | 56 |
| `TRANSFERS_TO` | Program to Program, through CICS | 46 |
| `CALLS` | Program to Program | 31 |
| `COPIED_TO` | Dataset to Dataset; `reshaped` is true when a sort rebuilds the record | 31 |
| `STARTS` | Transaction to Program | 30 |
| `SHOWS` | Program to Mapset | 21 |
| `DEFINES` | Step to Dataset | 20 |
| `SHAPED_BY` | Dataset to Copybook | 18 |
| `RUNS_AFTER` | Job to Job, with the schedule that says so | 12 |
| `QUERIES` | Program to Table | 4 |
| `INDEXES` | Dataset to Dataset | 3 |
| `SUBMITS` | Program to Job | 1 |

Every relation carries its source file and line.

`HARDCODES` and `SHAPED_BY` carry the demo. A sort step never names the copybook whose bytes it
sorts. The dataset between them connects the two: one end says which copybook lays out its records,
the other which steps name its bytes.

## Facts

A fact is a statement an agent recorded about an artifact, stored as a `Fact` node with an `ABOUT`
link. The attributes are `purpose`, `business_rule`, `change_status`, `change_risk`, `owner` and
`target_design`. An artifact has one current value per attribute. A later value gets the next version
number and a `SUPERSEDES` link to the one it replaces.

## Graph

Every node has the label `Artifact` and its kind as a second label. See
[schema.cypher](../queries/cypher/schema.cypher) for the constraints and indexes.

## Tables

[schema.sql](../queries/sql/schema.sql) creates `artifact`, `edge` and `field` for structure,
`source_line` for exact search, and `chunk` with `term` for ranked text and vector search. The
extensions are pgvector and pg_trgm.
