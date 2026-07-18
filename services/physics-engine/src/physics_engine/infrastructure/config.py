"""Physics-engine service configuration.

The physics engine writes per-frame kinematic/kinetic curves (centre-of-mass motion, ground
reaction force) into TimescaleDB, so it is configured against the time-series store.
"""

from __future__ import annotations

from athlord_persistence import TimescaleSettings
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level physics-engine settings.

    Attributes:
        service_name: Identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "physics-engine"
    version: str = "0.1.0"
    log_level: str = "INFO"


class PhysicsTimescaleSettings(TimescaleSettings):
    """TimescaleDB settings for the physics engine (schema defaults to ``physics``)."""

    schema_name: str = "physics"
