// Where a field's value goes: a narrower target cuts a widened value short without an error.
MATCH (:Copybook {name: $copybook})-[:HAS_FIELD]->(f:Field {name: $field})-[m:MOVES_TO]->(t:Field)
RETURN t.name AS target, t.length AS length, m.program AS program, m.file AS file, m.line AS line
ORDER BY target, program
