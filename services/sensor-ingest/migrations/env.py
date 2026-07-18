"""Alembic environment for the sensor-ingest service (TimescaleDB)."""

from __future__ import annotations

from athlord_persistence.alembic_support import run_migrations
from sensor_ingest.infrastructure.config import SensorTimescaleSettings
from sensor_ingest.infrastructure.db import models  # noqa: F401  (registers tables)
from sensor_ingest.infrastructure.db.base import Base

_settings = SensorTimescaleSettings()

run_migrations(
    target_metadata=Base.metadata,
    url=_settings.sync_url,
    version_table="alembic_version_sensor_ingest",
)
