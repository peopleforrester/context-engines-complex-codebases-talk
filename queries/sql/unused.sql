-- Artifacts of one kind that nothing links to through one relation.
SELECT name, path AS file FROM artifact a
WHERE kind = %(kind)s AND path IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM edge WHERE dst = a.id AND type = %(relation)s)
ORDER BY name
