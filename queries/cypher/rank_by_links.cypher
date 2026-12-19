// Artifacts of one kind ranked by how many others link to them through one relation.
MATCH (a:Artifact {kind: $kind})<-[r]-(n) WHERE type(r) = $relation
RETURN a.name AS name, count(DISTINCT n) AS total
ORDER BY total DESC, name LIMIT $limit
