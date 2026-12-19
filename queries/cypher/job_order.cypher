// Jobs scheduled before and after a job, how many links away, and in which schedule.
// A job can sit in several schedules, so each link must leave the schedule the next one enters.
MATCH path = (:Job {name: $job})-[:RUNS_AFTER*1..8]->(n:Job)
WITH n, relationships(path) AS links
WHERE all(i IN range(0, size(links) - 2) WHERE links[i].after_schedule = links[i + 1].schedule)
RETURN n.name AS job, 'before' AS side, links[0].schedule AS schedule, min(size(links)) AS level
UNION
MATCH path = (n:Job)-[:RUNS_AFTER*1..8]->(:Job {name: $job})
WITH n, relationships(path) AS links
WHERE all(i IN range(0, size(links) - 2) WHERE links[i].after_schedule = links[i + 1].schedule)
RETURN n.name AS job, 'after' AS side, links[-1].after_schedule AS schedule,
       min(size(links)) AS level
