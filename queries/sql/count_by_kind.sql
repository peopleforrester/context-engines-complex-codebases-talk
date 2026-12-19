-- How many artifacts of one kind the repository holds, leaving out system programs it only calls.
SELECT count(*) AS total, coalesce(sum(lines), 0) AS lines FROM artifact
WHERE kind = %(kind)s AND path IS NOT NULL
