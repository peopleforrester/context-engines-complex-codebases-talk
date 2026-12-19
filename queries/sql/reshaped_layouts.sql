-- Layouts downstream of a sort that rebuilds the record: the second copybook must match its output.
WITH RECURSIVE copies(dataset, datasets, step) AS (
    SELECT src, ARRAY[src], NULL::text FROM edge
    WHERE type = 'SHAPED_BY' AND dst = 'Copybook:' || %(copybook)s
    UNION ALL
    SELECT e.dst, c.datasets || e.dst,
           coalesce(c.step, CASE WHEN (e.props ->> 'reshaped')::boolean THEN e.props ->> 'step' END)
    FROM copies c JOIN edge e ON e.src = c.dataset AND e.type = 'COPIED_TO'
    WHERE cardinality(c.datasets) <= 5 AND e.dst <> ALL (c.datasets)
)
SELECT DISTINCT split_part(l.dst, ':', 2) AS copybook, split_part(c.dataset, ':', 2) AS dataset,
       split_part(p.src, ':', 2) AS program, p.file, p.line, c.step
FROM copies c
JOIN edge l ON l.src = c.dataset AND l.type = 'SHAPED_BY' AND l.dst <> 'Copybook:' || %(copybook)s
JOIN edge p ON p.dst = l.dst AND p.type = 'COPIES'
WHERE c.step IS NOT NULL
ORDER BY copybook, program
