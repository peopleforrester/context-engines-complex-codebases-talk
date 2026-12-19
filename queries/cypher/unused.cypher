// Artifacts of one kind that nothing links to through one relation.
MATCH (a:Artifact {kind: $kind})
WHERE a.path IS NOT NULL AND NOT EXISTS { ()-[r]->(a) WHERE type(r) = $relation }
RETURN a.name AS name, a.path AS file
ORDER BY name
