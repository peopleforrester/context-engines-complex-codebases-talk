// Everything that reaches a program: callers, menus, transactions, and the steps and jobs that run it.
MATCH (target:Program {name: $program})
MATCH path = (n)-[:CALLS|TRANSFERS_TO|STARTS|RUNS|HAS_STEP*1..5]->(target)
WHERE n <> target
WITH n, min(length(path)) AS level, collect(path) AS paths
WITH n, level, [p IN paths WHERE length(p) = level] AS shortest
UNWIND shortest AS p
WITH n, level, relationships(p)[0] AS link, nodes(p)[1] AS next
WITH n, level, link, next ORDER BY next.name, link.line
WITH n, level, head(collect({link: link, next: next})) AS first
RETURN n.kind AS kind, n.name AS name, type(first.link) AS relation, first.next.name AS next,
       first.link.file AS file, first.link.line AS line, level
ORDER BY level, kind, name
