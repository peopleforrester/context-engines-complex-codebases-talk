// Jobs scheduled before and after a job, and how many links away.
MATCH path = (:Job {name: $job})-[:RUNS_AFTER*1..8]->(n:Job)
WITH n, 'before' AS side, min(length(path)) AS level
RETURN n.name AS job, side, level
UNION
MATCH path = (:Job {name: $job})<-[:RUNS_AFTER*1..8]-(n:Job)
WITH n, 'after' AS side, min(length(path)) AS level
RETURN n.name AS job, side, level
