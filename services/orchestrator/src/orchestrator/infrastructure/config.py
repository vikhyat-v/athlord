"""Orchestrator service configuration."""

from __future__ import annotations

from athlord_persistence import PostgresSettings
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level orchestrator settings.

    Attributes:
        service_name: Identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "orchestrator"
    version: str = "0.1.0"
    log_level: str = "INFO"


class OrchestratorPostgresSettings(PostgresSettings):
    """PostgreSQL settings for the orchestrator (schema defaults to ``orchestrator``)."""

    schema_name: str = "orchestrator"
