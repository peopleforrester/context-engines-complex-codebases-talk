// The shortest chain between two artifacts, whichever way each link points.
MATCH (a:Artifact {id: $source}), (b:Artifact {id: $target})
MATCH path = shortestPath((a)-[*..8]-(b))
RETURN [n IN nodes(path) | n.id] AS chain, length(path) AS links,
       [r IN relationships(path) | type(r) + ' ' + r.file + ':' + r.line] AS evidence
