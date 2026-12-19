-- Artifacts of one kind ranked by lines of source.
SELECT name, lines AS total, path AS file FROM artifact
WHERE kind = %(kind)s AND lines IS NOT NULL ORDER BY lines DESC, name LIMIT %(limit)s
