// Write one checked fact, unless someone else changed the same slot since this copy was pulled.
// $base: the version the writer saw (0 when the slot was empty). No row back means a conflict.
MATCH (a:Artifact {id: $subject})
OPTIONAL MATCH (current:Fact {slot: $slot})
WHERE NOT EXISTS { (:Fact)-[:SUPERSEDES]->(current) }
WITH a, current WHERE coalesce(current.version, 0) = $base
CREATE (f:Fact {id: $slot + '#' + ($base + 1), slot: $slot, version: $base + 1, subject: $subject,
                attribute: $attribute, value: $value, file: $file, line: $line, quote: $quote,
                writer: $writer, at: datetime()})-[:ABOUT]->(a)
FOREACH (old IN CASE WHEN current IS NULL THEN [] ELSE [current] END |
         CREATE (f)-[:SUPERSEDES]->(old))
RETURN f.id AS id, f.version AS version
