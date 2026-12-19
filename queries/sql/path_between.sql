-- The shortest chain between two artifacts, whichever way each link points.
-- UNION keeps one row per (node, level), which is what stops hub nodes from multiplying paths.
WITH RECURSIVE link AS (
    SELECT src AS a, dst AS b, type, file, line FROM edge
    UNION ALL
    SELECT dst, src, type, file, line FROM edge
), reach(node, level) AS (
    SELECT %(source)s::text, 0
    UNION
    SELECT l.b, r.level + 1 FROM reach r JOIN link l ON l.a = r.node WHERE r.level < 8
), nearest AS MATERIALIZED (
    SELECT node, min(level) AS level FROM reach GROUP BY node
), back(node, level, chain, evidence) AS (
    SELECT node, level, ARRAY[node], ARRAY[]::text[] FROM nearest WHERE node = %(target)s
    UNION ALL
    SELECT p.a, b.level - 1, p.a || b.chain, p.why || b.evidence
    FROM back b CROSS JOIN LATERAL (
        SELECT l.a, l.type || ' ' || l.file || ':' || l.line AS why
        FROM link l JOIN nearest n ON n.node = l.a AND n.level = b.level - 1
        WHERE l.b = b.node ORDER BY l.a, why LIMIT 1) AS p
    WHERE b.level > 0
)
SELECT chain, cardinality(chain) - 1 AS links, evidence FROM back WHERE level = 0
