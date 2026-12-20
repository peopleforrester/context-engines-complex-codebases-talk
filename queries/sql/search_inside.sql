-- Vector search within the source files of the artifacts a request is about.
SELECT c.file, c.first_line AS line, c.last_line, c.text,
       1 - (c.embedding <=> %(embedding)s::vector) AS score
FROM chunk c
WHERE c.file IN (SELECT path FROM artifact WHERE id = ANY(%(ids)s))
ORDER BY c.embedding <=> %(embedding)s::vector, c.id LIMIT %(limit)s
