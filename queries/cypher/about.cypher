// One artifact and its direct links.
MATCH (a:Artifact {id: $id})
OPTIONAL MATCH (a)-[r]-(n:Artifact)
WITH a, r, n, startNode(r) = a AS outgoing ORDER BY type(r), n.name, r.line
RETURN a.kind AS kind, a.name AS name, a.path AS file, coalesce(a.line, 1) AS line,
       a.lines AS lines, a.start AS start, a.length AS length, a.picture AS picture,
       [x IN collect(DISTINCT {relation: type(r), outgoing: outgoing, kind: n.kind, name: n.name})
        WHERE x.relation IS NOT NULL] AS links
