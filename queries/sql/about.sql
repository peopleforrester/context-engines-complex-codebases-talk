-- One artifact and its direct links.
SELECT a.kind, a.name, a.path AS file, coalesce((a.props ->> 'line')::int, 1) AS line, a.lines,
       (a.props ->> 'start')::int AS start, (a.props ->> 'length')::int AS length,
       a.props ->> 'picture' AS picture,
       coalesce((SELECT jsonb_agg(DISTINCT jsonb_build_object(
                    'relation', e.type, 'outgoing', e.src = a.id, 'kind', n.kind, 'name', n.name))
                 FROM edge e JOIN artifact n
                      ON n.id = CASE WHEN e.src = a.id THEN e.dst ELSE e.src END
                 WHERE a.id IN (e.src, e.dst)), '[]') AS links
FROM artifact a WHERE a.id = %(id)s
