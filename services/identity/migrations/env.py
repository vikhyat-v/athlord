"""Alembic environment for the identity service.

Delegates the offline/online run logic to ``athlord_persistence.alembic_support`` so this file
only supplies what is service-specific: the target metadata and the connection URL. Importing
the models module registers every table on ``Base.metadata`` for autogeneration.
"""

from __future__ import annotations

from athlord_persistence.alembic_support import run_migrations
from identity.infrastructure.config import IdentityPostgresSettings
from identity.infrastructure.db import models  # noqa: F401  (registers tables)
from identity.infrastructure.db.base import Base

_settings = IdentityPostgresSettings()

run_migrations(
    target_metadata=Base.metadata,
    url=_settings.sync_url,
    version_table="alembic_version_identity",
)
