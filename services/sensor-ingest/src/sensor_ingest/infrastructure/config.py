"""Sensor-ingest service configuration.

This context normalizes wearable/IMU/force-plate streams into the TimescaleDB time-series
store, so it is configured with :class:`TimescaleSettings` rather than the operational
PostgreSQL settings.
"""

from __future__ import annotations

from athlord_persistence import TimescaleSettings
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Top-level sensor-ingest settings.

    Attributes:
        service_name: Identifier used in logs and telemetry.
        version: Deployed service version.
        log_level: Root log level name.
    """

    model_config = SettingsConfigDict(env_prefix="ATHLORD_", extra="ignore")

    service_name: str = "sensor-ingest"
    version: str = "0.1.0"
    log_level: str = "INFO"


class SensorTimescaleSettings(TimescaleSettings):
    """TimescaleDB settings for the sensor context (schema defaults to ``sensor``)."""

    schema_name: str = "sensor"
