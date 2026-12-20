-- For a program or job: each file it reads or writes, and who else reads or writes that file.
-- The jobs that run the program, and the programs the job runs, are the subject itself.
WITH part AS (
    SELECT %(subject)s AS id
    UNION SELECT dst FROM edge WHERE src = %(subject)s AND type = 'HAS_STEP'
), used AS (
    SELECT DISTINCT ON (dst, type) dst AS dataset, type AS use, file, line
    FROM edge WHERE src IN (SELECT id FROM part) AND type IN ('READS', 'WRITES')
    ORDER BY dst, type, file, line
), self AS (
    SELECT id FROM part
    UNION SELECT src FROM edge WHERE dst = %(subject)s AND type = 'RUNS'
    UNION SELECT dst FROM edge WHERE src IN (SELECT id FROM part) AND type = 'RUNS'
), others AS (
    SELECT e.dst AS dataset, e.type AS other_use, coalesce(o.src, e.src) AS other
    FROM edge e LEFT JOIN edge o ON o.dst = e.src AND o.type = 'HAS_STEP'
    WHERE e.type IN ('READS', 'WRITES') AND e.src NOT IN (SELECT id FROM self)
)
SELECT DISTINCT split_part(u.dataset, ':', 2) AS dataset, u.use, u.file, u.line,
       split_part(o.other, ':', 1) AS other_kind, split_part(o.other, ':', 2) AS other, o.other_use
FROM used u LEFT JOIN others o USING (dataset)
ORDER BY use DESC, dataset, other_use, other_kind, other
