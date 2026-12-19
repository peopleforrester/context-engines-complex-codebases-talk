-- Programs that include a copybook, with the line that includes it.
SELECT split_part(src, ':', 2) AS program, file, line
FROM edge WHERE type = 'COPIES' AND dst = 'Copybook:' || %(copybook)s
ORDER BY program
