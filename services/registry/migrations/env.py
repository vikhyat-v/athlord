"""Alembic environment for the registry service.

Registers both the operational and medical models on ``Base.metadata`` and delegates the run
logic to the shared helper. ``include_schemas`` is enabled there so autogenerate sees the
``medical`` schema alongside ``registry``.
"""

from __future__ import annotations

from athlord_persistence.alembic_support import run_migrations
from registry.infrastructure.config import RegistryPostgresSettings
from registry.infrastructure.db import models  # noqa: F401  (registers tables)
from registry.infrastructure.db.base import Base

_settings = RegistryPostgresSettings()

run_migrations(
    target_metadata=Base.metadata,
    url=_settings.sync_url,
    version_table="alembic_version_registry",
)
