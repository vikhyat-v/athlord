"""Registry service configuration.

The registry owns two PostgreSQL schemas: ``registry`` for operational athlete/team/match data
and ``medical`` for access-restricted health data (segregated per
``docs/architecture/05-data-architecture.md``).
"""

from __future__ import annotations

from athlord_persistence import PostgresSettings
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level registry service settings.

    Attributes:
        service_name: Identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
        medical_schema: Name of the restricted medical schema.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "registry"
    version: str = "0.1.0"
    log_level: str = "INFO"
    medical_schema: str = "medical"


class RegistryPostgresSettings(PostgresSettings):
    """PostgreSQL settings for the registry context (schema defaults to ``registry``)."""

    schema_name: str = "registry"
