// Identity and lookup for the dependency graph and the facts recorded on it.
CREATE CONSTRAINT artifact_id IF NOT EXISTS FOR (n:Artifact) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT fact_id IF NOT EXISTS FOR (f:Fact) REQUIRE f.id IS UNIQUE;
CREATE INDEX artifact_name IF NOT EXISTS FOR (n:Artifact) ON (n.name);
CREATE INDEX fact_slot IF NOT EXISTS FOR (f:Fact) ON (f.slot);
