"""Biomechanics-engine service configuration.

The biomechanics engine writes per-frame joint kinematics (angles, angular velocity, moments)
into TimescaleDB, so it is configured against the time-series store.
"""

from __future__ import annotations

from athlord_persistence import TimescaleSettings
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level biomechanics-engine settings.

    Attributes:
        service_name: Identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "biomechanics-engine"
    version: str = "0.1.0"
    log_level: str = "INFO"


class BiomechanicsTimescaleSettings(TimescaleSettings):
    """TimescaleDB settings for the biomechanics engine (schema ``biomechanics``)."""

    schema_name: str = "biomechanics"
