// Layouts downstream of a sort that rebuilds the record: the second copybook must match its output.
MATCH (:Copybook {name: $copybook})<-[:SHAPED_BY]-(d:Dataset)
MATCH copies = (d)-[:COPIED_TO*1..5]->(e:Dataset)-[:SHAPED_BY]->(other:Copybook)
WHERE any(r IN relationships(copies)[..-1] WHERE r.reshaped) AND other.name <> $copybook
MATCH (p:Program)-[use:COPIES]->(other)
WITH other, e, p, use, copies ORDER BY length(copies)
WITH other, e, p, use, head(collect(copies)) AS copies
RETURN other.name AS copybook, e.name AS dataset, p.name AS program, use.file AS file,
       use.line AS line, [r IN relationships(copies) WHERE r.reshaped | r.step][0] AS step
ORDER BY copybook, program
