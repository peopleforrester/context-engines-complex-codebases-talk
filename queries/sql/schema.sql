-- Tables, full-text and vectors for one codebase, in one Postgres database.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
DROP TABLE IF EXISTS artifact, edge, field, source_line, chunk, term, description CASCADE;
CREATE TABLE artifact (
    id text PRIMARY KEY, kind text NOT NULL, name text NOT NULL, path text, lines int,
    props jsonb NOT NULL);
CREATE TABLE edge (
    id int PRIMARY KEY, src text NOT NULL REFERENCES artifact, type text NOT NULL,
    dst text NOT NULL REFERENCES artifact, file text NOT NULL, line int NOT NULL,
    props jsonb NOT NULL);
CREATE TABLE field (
    copybook text NOT NULL, record text NOT NULL, name text NOT NULL, level int NOT NULL,
    start int NOT NULL, length int NOT NULL, picture text NOT NULL, line int NOT NULL);
CREATE TABLE source_line (file text, line int, text text NOT NULL, PRIMARY KEY (file, line));
CREATE TABLE chunk (
    id int PRIMARY KEY, file text NOT NULL, first_line int NOT NULL, last_line int NOT NULL,
    text text NOT NULL,
    words tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED,
    words_count int GENERATED ALWAYS AS (length(to_tsvector('english', text))) STORED,
    embedding vector(384) NOT NULL);
-- One row per word per passage, filled from chunk.words after loading; BM25 reads it.
CREATE TABLE term (lexeme text NOT NULL, chunk int NOT NULL REFERENCES chunk, uses int NOT NULL,
                   PRIMARY KEY (lexeme, chunk));
CREATE INDEX ON edge (dst, type);
CREATE INDEX ON edge (src, type);
CREATE INDEX ON source_line USING gin (text gin_trgm_ops);
CREATE INDEX ON chunk USING hnsw (embedding vector_cosine_ops);
-- What the codebase says about each artifact in plain words.
CREATE TABLE description (
    id text PRIMARY KEY REFERENCES artifact, text text NOT NULL, embedding vector(384) NOT NULL);
