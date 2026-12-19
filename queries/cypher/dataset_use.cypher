// Who touches a dataset: programs and steps that read, write, define or copy it, and its layout.
MATCH (d:Dataset {name: $dataset})-[r]-(n)
WITH d, r, n, startNode(r) = n AS incoming
RETURN n.kind AS kind, n.name AS name, type(r) AS relation, incoming, r.file AS file, r.line AS line
ORDER BY relation, kind, name, file, line, incoming
