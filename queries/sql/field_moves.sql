-- Where a field's value goes: a narrower target cuts a widened value short without an error.
SELECT t.name AS target, (t.props ->> 'length')::int AS length, m.props ->> 'program' AS program,
       m.file, m.line
FROM edge m JOIN artifact t ON t.id = m.dst
WHERE m.type = 'MOVES_TO' AND m.src = 'Field:' || %(field)s
  AND split_part(%(field)s, '.', 1) = %(copybook)s
ORDER BY target, program
