-- Vector search: passages closest in meaning to the question.
SELECT file, first_line AS line, last_line, text, 1 - (embedding <=> %(embedding)s::vector) AS score
FROM chunk ORDER BY embedding <=> %(embedding)s::vector LIMIT %(limit)s
