// For a program or job: each file it reads or writes, and who else reads or writes that file.
// The jobs that run the program, and the programs the job runs, are the subject itself.
MATCH (s:Artifact {id: $subject})-[:HAS_STEP*0..1]->(part)-[u:READS|WRITES]->(d:Dataset)
WITH s, d, type(u) AS use, u ORDER BY u.file, u.line
WITH s, d, use, head(collect(u)) AS u
OPTIONAL MATCH (d)<-[v:READS|WRITES]-(n)
WHERE n <> s AND NOT (s)-[:HAS_STEP]->(n) AND NOT (n)-[:RUNS]->(s)
  AND NOT EXISTS { (s)-[:HAS_STEP]->()-[:RUNS]->(n) }
OPTIONAL MATCH (owner)-[:HAS_STEP]->(n)
WITH d, use, u, type(v) AS other_use, coalesce(owner, n) AS other
RETURN DISTINCT d.name AS dataset, use, u.file AS file, u.line AS line,
       other.kind AS other_kind, other.name AS other, other_use
ORDER BY use DESC, dataset, other_use, other_kind, other
