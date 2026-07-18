"""Tests for the shared persistence primitives (no live database required)."""

from __future__ import annotations

import uuid

from athlord_persistence import (
    NAMING_CONVENTION,
    PostgresSettings,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    build_base,
)
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column


def test_build_base_isolates_metadata_per_schema() -> None:
    base_a = build_base("identity")
    base_b = build_base("registry")

    assert base_a.metadata is not base_b.metadata
    assert base_a.metadata.schema == "identity"
    assert base_b.metadata.schema == "registry"
    assert base_a.metadata.naming_convention == NAMING_CONVENTION


def test_mixins_contribute_columns() -> None:
    base = build_base("identity")

    class Widget(base, UUIDPrimaryKeyMixin, TimestampMixin):  # type: ignore[misc, valid-type]
        __tablename__ = "widgets"
        name: Mapped[str] = mapped_column(String(50))

    table = Widget.__table__
    assert {"id", "name", "created_at", "updated_at"} <= set(table.columns.keys())
    assert table.schema == "identity"

    # The UUID primary key is populated by a client-side default at flush time (before the
    # transaction commits), which is what the transactional-outbox pattern relies on.
    id_default = table.columns["id"].default
    assert id_default is not None and id_default.is_callable
    assert isinstance(id_default.arg(None), uuid.UUID)


def test_sync_url_uses_psycopg_driver() -> None:
    settings = PostgresSettings(host="db", port=5432, user="u", password="p", db="d")
    assert settings.sync_url == "postgresql+psycopg://u:p@db:5432/d"
