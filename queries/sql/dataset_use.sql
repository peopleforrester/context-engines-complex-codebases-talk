-- Who touches a dataset: programs and steps that read, write, define or copy it, and its layout.
SELECT split_part(n, ':', 1) AS kind, split_part(n, ':', 2) AS name, type AS relation, incoming,
       file, line
FROM (SELECT src AS n, type, true AS incoming, file, line FROM edge
      WHERE dst = 'Dataset:' || %(dataset)s
      UNION ALL
      SELECT dst, type, false, file, line FROM edge WHERE src = 'Dataset:' || %(dataset)s) AS t
ORDER BY relation, kind, name, file, line, incoming
