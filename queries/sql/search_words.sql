-- Full-text search ranked with BM25: rare words count for more, long passages for less.
-- Postgres's own ts_rank has no notion of how rare a word is, so the ranking is written out.
WITH wanted AS (
    SELECT lexeme FROM unnest(to_tsvector('english', %(text)s))
), size AS (
    SELECT count(*)::float AS passages, avg(words_count) AS average FROM chunk
), rarity AS (
    SELECT t.lexeme, ln(1 + (s.passages - count(*) + 0.5) / (count(*) + 0.5)) AS weight
    FROM term t JOIN wanted USING (lexeme) CROSS JOIN size s GROUP BY t.lexeme, s.passages
), ranked AS (
    SELECT t.chunk, sum(r.weight * t.uses * 2.2
                        / (t.uses + 1.2 * (0.25 + 0.75 * c.words_count / s.average))) AS score
    FROM term t JOIN rarity r USING (lexeme) JOIN chunk c ON c.id = t.chunk CROSS JOIN size s
    GROUP BY t.chunk
)
SELECT c.file, c.first_line AS line, c.last_line, c.text, r.score
FROM ranked r JOIN chunk c ON c.id = r.chunk
ORDER BY r.score DESC, c.id LIMIT %(limit)s
