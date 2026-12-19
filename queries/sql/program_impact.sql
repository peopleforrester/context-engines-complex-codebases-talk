-- Everything that reaches a program: callers, menus, transactions, the steps and jobs that run it.
WITH RECURSIVE reach(node, level) AS (
    SELECT 'Program:' || %(program)s, 0
    UNION
    SELECT e.src, r.level + 1
    FROM reach r JOIN edge e ON e.dst = r.node
    WHERE e.type IN ('CALLS', 'TRANSFERS_TO', 'STARTS', 'RUNS', 'HAS_STEP') AND r.level < 5
), nearest AS (
    SELECT node, min(level) AS level FROM reach GROUP BY node
)
SELECT DISTINCT ON (n.level, split_part(n.node, ':', 1), split_part(n.node, ':', 2))
       split_part(n.node, ':', 1) AS kind, split_part(n.node, ':', 2) AS name, e.type AS relation,
       split_part(e.dst, ':', 2) AS next, e.file, e.line, n.level
FROM nearest n
JOIN edge e ON e.src = n.node
     AND e.type IN ('CALLS', 'TRANSFERS_TO', 'STARTS', 'RUNS', 'HAS_STEP')
JOIN nearest m ON m.node = e.dst AND m.level = n.level - 1
WHERE n.level > 0
ORDER BY n.level, kind, name, next, e.line
