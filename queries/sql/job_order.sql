-- Jobs scheduled before and after a job, and how many links away.
WITH RECURSIVE walk(node, side, level) AS (
    SELECT 'Job:' || %(job)s, side, 0 FROM (VALUES ('before'), ('after')) AS s(side)
    UNION
    SELECT CASE WHEN w.side = 'before' THEN e.dst ELSE e.src END, w.side, w.level + 1
    FROM walk w JOIN edge e ON e.type = 'RUNS_AFTER'
         AND w.node = CASE WHEN w.side = 'before' THEN e.src ELSE e.dst END
    WHERE w.level < 8
)
SELECT split_part(node, ':', 2) AS job, side, min(level) AS level
FROM walk WHERE level > 0 GROUP BY node, side
