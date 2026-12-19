-- What a layout change reaches: from a copybook to the byte positions written as numbers.
-- copybook: the copybook. from_byte: first byte that changes; positions ending before it are safe.
WITH RECURSIVE copies(dataset, datasets) AS (
    SELECT src, ARRAY[src] FROM edge
    WHERE type = 'SHAPED_BY' AND dst = 'Copybook:' || %(copybook)s
    UNION ALL
    SELECT e.dst, c.datasets || e.dst
    FROM copies c JOIN edge e ON e.src = c.dataset AND e.type = 'COPIED_TO'
    WHERE NOT (e.props ->> 'reshaped')::boolean
      AND cardinality(c.datasets) <= 4 AND e.dst <> ALL (c.datasets)
), found AS (
    SELECT DISTINCT ON (h.id) h.*, c.datasets
    FROM copies c JOIN edge h ON h.dst = c.dataset AND h.type = 'HARDCODES'
    WHERE (h.props ->> 'start')::int + (h.props ->> 'length')::int > %(from_byte)s
    ORDER BY h.id, cardinality(c.datasets), c.datasets
)
SELECT split_part(f.src, ':', 1) AS holder_kind, split_part(f.src, ':', 2) AS holder, f.file, f.line, f.props ->> 'text' AS text,
       (f.props ->> 'start')::int AS start, (f.props ->> 'length')::int AS length,
       f.props ->> 'label' AS label,
       -- The chain names a program that writes the file when there is one.
       (SELECT split_part(p.src, ':', 2) FROM edge p
        JOIN edge u ON u.src = p.src AND u.type IN ('READS', 'WRITES') AND u.dst = f.datasets[1]
        WHERE p.type = 'COPIES' AND p.dst = 'Copybook:' || %(copybook)s
        ORDER BY u.type DESC, p.src LIMIT 1) AS program,
       ARRAY(SELECT split_part(d, ':', 2) FROM unnest(f.datasets) WITH ORDINALITY AS t(d, i)
             ORDER BY i) AS datasets,
       cardinality(f.datasets) + 2 AS level
FROM found f
ORDER BY level, holder_kind DESC, file, line, start
