-- Artifacts of one kind ranked by how many others link to them through one relation.
SELECT split_part(dst, ':', 2) AS name, count(DISTINCT src) AS total
FROM edge WHERE type = %(relation)s AND dst LIKE %(kind)s || ':%%'
GROUP BY dst ORDER BY total DESC, name LIMIT %(limit)s
