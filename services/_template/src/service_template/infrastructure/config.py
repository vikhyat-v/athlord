"""12-factor configuration loaded from the environment.

No secrets in code or images; everything is injected via environment variables (or a secret
manager in production).
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Service configuration sourced from environment variables.

    Attributes:
        service_name: Human-readable service identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "service-template"
    version: str = "0.1.0"
    log_level: str = "INFO"
