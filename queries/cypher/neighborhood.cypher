// Everything within three links of the named nodes, nearest first, ignoring what the links mean.
// The measurement uses this as the graph without an ontology.
MATCH (seed:Artifact) WHERE seed.id IN $ids
MATCH path = (seed)-[*1..3]-(n:Artifact)
WITH n, min(length(path)) AS distance, head(collect(path)) AS path
WITH n, distance, last(relationships(path)) AS link
RETURN startNode(link).name AS source, type(link) AS relation, endNode(link).name AS target,
       link.file AS file, link.line AS line, distance
ORDER BY distance, source, target LIMIT 400
