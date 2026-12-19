// Programs that include a copybook, with the line that includes it.
MATCH (p:Program)-[r:COPIES]->(:Copybook {name: $copybook})
RETURN p.name AS program, r.file AS file, r.line AS line
ORDER BY program
