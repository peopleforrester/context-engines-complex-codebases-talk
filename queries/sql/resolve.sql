-- Artifacts whose description is closest in meaning to a request that names none.
SELECT d.id, a.kind, a.name, d.text, 1 - (d.embedding <=> %(embedding)s::vector) AS score
FROM description d JOIN artifact a USING (id)
ORDER BY d.embedding <=> %(embedding)s::vector, d.id LIMIT %(limit)s
