"""Alembic environment for the orchestrator service."""

from __future__ import annotations

from athlord_persistence.alembic_support import run_migrations
from orchestrator.infrastructure.config import OrchestratorPostgresSettings
from orchestrator.infrastructure.db import models  # noqa: F401  (registers tables)
from orchestrator.infrastructure.db.base import Base

_settings = OrchestratorPostgresSettings()

run_migrations(
    target_metadata=Base.metadata,
    url=_settings.sync_url,
    version_table="alembic_version_orchestrator",
)
