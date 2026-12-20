-- Which of these words occur nowhere in the code or its documents.
SELECT w.word FROM unnest(%(words)s::text[]) AS w(word)
WHERE to_tsvector('english', w.word) <> ''::tsvector
  AND NOT EXISTS (
    SELECT 1 FROM term t
    WHERE t.lexeme IN (SELECT lexeme FROM unnest(to_tsvector('english', w.word))))
