// A lane: the artifacts an agent owns, and the ring of neighbors it may read but not write.
MATCH (seed:Artifact) WHERE seed.id IN $seeds
OPTIONAL MATCH path = (seed)-[*1..2]-(n:Artifact)
WHERE NOT n:Field AND all(m IN nodes(path)[1..-1] WHERE NOT m:Copybook OR m.id IN $seeds)
WITH collect(DISTINCT seed) + collect(DISTINCT n) AS found
UNWIND found AS a
WITH collect(DISTINCT a) AS lane
RETURN [a IN lane | properties(a)] AS artifacts,
       COLLECT { MATCH (x:Artifact)-[r]->(y:Artifact) WHERE x IN lane AND y IN lane
                 RETURN {src: x.id, type: type(r), dst: y.id, props: properties(r)} } AS links,
       COLLECT { MATCH (f:Fact)-[:ABOUT]->(x:Artifact)
                 WHERE x IN lane AND NOT EXISTS { (:Fact)-[:SUPERSEDES]->(f) }
                 RETURN properties(f) } AS facts
