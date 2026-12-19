// How many artifacts of one kind the repository holds, leaving out programs it only calls.
MATCH (a:Artifact {kind: $kind}) WHERE a.path IS NOT NULL
RETURN count(*) AS total, sum(coalesce(a.lines, 0)) AS lines
