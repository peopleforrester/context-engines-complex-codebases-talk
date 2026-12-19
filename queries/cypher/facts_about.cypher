// Current facts recorded on these artifacts. A replaced fact has a SUPERSEDES arrow into it.
MATCH (f:Fact)-[:ABOUT]->(a:Artifact)
WHERE a.id IN $ids AND NOT EXISTS { (:Fact)-[:SUPERSEDES]->(f) }
RETURN a.id AS id, a.name AS subject, f.attribute AS attribute, f.value AS value, f.file AS file,
       f.line AS line, f.id AS fact, f.version AS version
ORDER BY subject, attribute
