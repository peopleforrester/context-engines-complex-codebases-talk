-- Jobs scheduled before and after a job, how many links away, and in which schedule.
-- A job can sit in several schedules, so each link must leave the schedule the next one enters.
WITH RECURSIVE link AS (
    SELECT src, dst, props ->> 'schedule' AS schedule, props ->> 'after_schedule' AS after_schedule
    FROM edge WHERE type = 'RUNS_AFTER'
), before(node, start, here, level) AS (
    SELECT dst, schedule, after_schedule, 1 FROM link WHERE src = 'Job:' || %(job)s
    UNION
    SELECT l.dst, b.start, l.after_schedule, b.level + 1
    FROM before b JOIN link l ON l.src = b.node AND l.schedule = b.here WHERE b.level < 8
), after(node, start, here, level) AS (
    SELECT src, after_schedule, schedule, 1 FROM link WHERE dst = 'Job:' || %(job)s
    UNION
    SELECT l.src, a.start, l.schedule, a.level + 1
    FROM after a JOIN link l ON l.dst = a.node AND l.after_schedule = a.here WHERE a.level < 8
)
SELECT split_part(node, ':', 2) AS job, 'before' AS side, start AS schedule, min(level) AS level
FROM before GROUP BY node, start
UNION ALL
SELECT split_part(node, ':', 2), 'after', start, min(level) FROM after GROUP BY node, start
