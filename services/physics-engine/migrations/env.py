"""Alembic environment for the physics-engine service (TimescaleDB)."""

from __future__ import annotations

from athlord_persistence.alembic_support import run_migrations
from physics_engine.infrastructure.config import PhysicsTimescaleSettings
from physics_engine.infrastructure.db import models  # noqa: F401  (registers tables)
from physics_engine.infrastructure.db.base import Base

_settings = PhysicsTimescaleSettings()

run_migrations(
    target_metadata=Base.metadata,
    url=_settings.sync_url,
    version_table="alembic_version_physics_engine",
)
