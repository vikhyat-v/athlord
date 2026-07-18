"""Athlord shared persistence toolkit.

Public API for relational services. ``alembic_support`` is intentionally *not* re-exported
here so importing the runtime helpers never requires Alembic to be installed.
"""

from __future__ import annotations

from athlord_persistence.base import (
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    build_base,
)
from athlord_persistence.naming import NAMING_CONVENTION
from athlord_persistence.outbox import InboxEntryMixin, OutboxEntryMixin
from athlord_persistence.session import Database
from athlord_persistence.settings import PostgresSettings, TimescaleSettings

__all__ = [
    "NAMING_CONVENTION",
    "Database",
    "InboxEntryMixin",
    "OutboxEntryMixin",
    "PostgresSettings",
    "TimescaleSettings",
    "TimestampMixin",
    "UUIDPrimaryKeyMixin",
    "build_base",
]
