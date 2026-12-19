// Artifacts of one kind ranked by lines of source.
MATCH (a:Artifact {kind: $kind}) WHERE a.lines IS NOT NULL
RETURN a.name AS name, a.lines AS total, a.path AS file
ORDER BY total DESC, name LIMIT $limit
