"""Identity service configuration.

Extends the general service settings with the PostgreSQL connection this service owns. The
schema defaults to ``identity`` so the bounded context's tables are namespaced and never
collide with co-located services sharing the same database instance.
"""

from __future__ import annotations

from athlord_persistence import PostgresSettings
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level identity service settings.

    Attributes:
        service_name: Identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "identity"
    version: str = "0.1.0"
    log_level: str = "INFO"


class IdentityPostgresSettings(PostgresSettings):
    """PostgreSQL settings for the identity context (schema defaults to ``identity``)."""

    schema_name: str = "identity"
