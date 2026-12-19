-- Named fields of one copybook that overlap a byte range, most specific first.
SELECT name, start, length FROM field
WHERE copybook = %(copybook)s AND name <> 'FILLER' AND level > 1
  AND start < %(start)s + %(length)s AND start + length > %(start)s
ORDER BY (start = %(start)s) DESC, length, start LIMIT 3
