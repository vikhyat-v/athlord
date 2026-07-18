"""Alembic environment for the rag-evidence corpus catalog (PostgreSQL)."""

from __future__ import annotations

from athlord_persistence.alembic_support import run_migrations
from rag_evidence.infrastructure.config import RagPostgresSettings
from rag_evidence.infrastructure.db import models  # noqa: F401  (registers tables)
from rag_evidence.infrastructure.db.base import Base

_settings = RagPostgresSettings()

run_migrations(
    target_metadata=Base.metadata,
    url=_settings.sync_url,
    version_table="alembic_version_rag_evidence",
)
