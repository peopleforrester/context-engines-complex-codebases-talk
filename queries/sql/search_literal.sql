-- Lines that contain an exact string. The trigram index serves the LIKE.
SELECT file, line, text FROM source_line
WHERE text ILIKE '%%' || %(literal)s || '%%'
ORDER BY file, line LIMIT %(limit)s
