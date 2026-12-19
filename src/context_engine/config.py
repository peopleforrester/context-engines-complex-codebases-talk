# ABOUTME: Connection settings from the environment, defaulting to the compose file.
# ABOUTME: Also loads the named query files, so every query the engine runs can be opened.
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import cache

from context_engine.corpus import ROOT


@dataclass(frozen=True)
class Settings:
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    postgres: str


def settings() -> Settings:
    env = os.environ.get
    return Settings(
        env("CONTEXT_ENGINE_NEO4J_URI", "bolt://127.0.0.1:17687"),
        env("CONTEXT_ENGINE_NEO4J_USER", "neo4j"),
        env("CONTEXT_ENGINE_NEO4J_PASSWORD", "context-engine"),
        env(
            "CONTEXT_ENGINE_POSTGRES",
            "postgresql://postgres:context-engine@127.0.0.1:15433/context_engine",
        ),
    )


@cache
def query(language: str, name: str) -> str:
    """Text of `queries/<language>/<name>`."""
    suffix = {"cypher": "cypher", "sql": "sql"}[language]
    return (ROOT / "queries" / language / f"{name}.{suffix}").read_text()
