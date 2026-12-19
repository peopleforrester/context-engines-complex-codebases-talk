-- Full-text search: passages sharing any word with the question, best rank first.
SELECT c.file, c.first_line AS line, c.last_line, c.text, ts_rank_cd(c.words, q.terms) AS score
FROM chunk c
CROSS JOIN (SELECT CAST(replace(CAST(plainto_tsquery('english', %(text)s) AS text), '&', '|')
                        AS tsquery) AS terms) AS q
WHERE c.words @@ q.terms
ORDER BY score DESC, c.id LIMIT %(limit)s
