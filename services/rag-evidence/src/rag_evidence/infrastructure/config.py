"""RAG / Evidence service configuration.

This context spans two stores: a relational PostgreSQL catalog (schema ``rag``) describing the
scientific corpus, and a Qdrant collection holding the chunk embeddings. Each has its own
settings object sourced from a distinct environment prefix.
"""

from __future__ import annotations

from athlord_persistence import PostgresSettings
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level RAG service settings.

    Attributes:
        service_name: Identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "rag-evidence"
    version: str = "0.1.0"
    log_level: str = "INFO"


class RagPostgresSettings(PostgresSettings):
    """PostgreSQL settings for the corpus catalog (schema defaults to ``rag``)."""

    schema_name: str = "rag"


class QdrantSettings(BaseSettings):
    """Qdrant vector-store connection and collection configuration.

    Attributes:
        url: Base URL of the Qdrant service.
        api_key: Optional API key for authenticated deployments.
        collection: Name of the evidence collection.
        vector_size: Embedding dimensionality (must match the embedding model).
        distance: Similarity metric (``"Cosine"``, ``"Dot"``, ``"Euclid"``).
    """

    model_config = SettingsConfigDict(env_prefix="QDRANT_", extra="ignore")

    url: str = "http://localhost:6333"
    api_key: str | None = None
    collection: str = "evidence_chunks"
    vector_size: int = Field(default=1024, ge=1)
    distance: str = "Cosine"
