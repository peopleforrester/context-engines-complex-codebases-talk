// What a layout change reaches: from a copybook to the byte positions written as numbers.
// $copybook: the copybook. $from_byte: first byte that changes; positions ending before it are safe.
MATCH (c:Copybook {name: $copybook})<-[:SHAPED_BY]-(d:Dataset)
MATCH copies = (d)-[:COPIED_TO*0..4]->(e:Dataset)
WHERE none(r IN relationships(copies) WHERE r.reshaped)
MATCH (s:Artifact)-[h:HARDCODES]->(e)
WHERE h.start + h.length > $from_byte
WITH c, s, h, e, copies ORDER BY length(copies)
WITH c, s, h, e, head(collect(copies)) AS copies
OPTIONAL MATCH (c)<-[:COPIES]-(p:Program)-[use:READS|WRITES]->(first:Dataset)
WHERE first = nodes(copies)[0]
// The chain names a program that writes the file when there is one.
WITH s, h, e, copies, p, use ORDER BY type(use) DESC, p.name
WITH s, h, e, copies, head(collect(p.name)) AS program
RETURN s.kind AS holder_kind, s.name AS holder, h.file AS file, h.line AS line, h.text AS text, h.start AS start,
       h.length AS length, h.label AS label, program,
       [n IN nodes(copies) | n.name] AS datasets, length(copies) + 3 AS level
ORDER BY level, holder_kind DESC, file, line, start
