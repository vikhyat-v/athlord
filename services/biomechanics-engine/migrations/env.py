"""Alembic environment for the biomechanics-engine service (TimescaleDB)."""

from __future__ import annotations

from athlord_persistence.alembic_support import run_migrations
from biomechanics_engine.infrastructure.config import BiomechanicsTimescaleSettings
from biomechanics_engine.infrastructure.db import models  # noqa: F401  (registers tables)
from biomechanics_engine.infrastructure.db.base import Base

_settings = BiomechanicsTimescaleSettings()

run_migrations(
    target_metadata=Base.metadata,
    url=_settings.sync_url,
    version_table="alembic_version_biomechanics_engine",
)
