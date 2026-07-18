"""Declarative-base factory and common column mixins.

Every service defines its *own* declarative base (and therefore its own ``MetaData``) via
:func:`build_base`. Bases are deliberately **not** shared across services: sharing one base
would merge all services' tables into a single metadata object and violate the rule that each
bounded context owns an isolated schema (see ``docs/architecture/02-bounded-contexts.md``).
What *is* shared is the naming convention and the reusable mixins below.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, MetaData, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from athlord_persistence.naming import NAMING_CONVENTION


def build_base(schema: str | None = None) -> type[DeclarativeBase]:
    """Create a fresh declarative base bound to an optional PostgreSQL schema.

    Args:
        schema: The PostgreSQL schema name this base's tables live in (e.g. ``"identity"``).
            ``None`` places tables in the default ``public`` schema.

    Returns:
        A new :class:`sqlalchemy.orm.DeclarativeBase` subclass with the shared naming
        convention applied and the schema pre-configured.
    """
    service_metadata = MetaData(schema=schema, naming_convention=NAMING_CONVENTION)

    class Base(DeclarativeBase):
        """Service-local declarative base with Athlord naming conventions."""

        metadata = service_metadata

    return Base


class UUIDPrimaryKeyMixin:
    """Adds a UUID ``id`` primary key defaulted client-side for outbox friendliness.

    Generating the id in Python (rather than via a database default) lets a service reference
    a row's id *before* the transaction commits, which the transactional-outbox pattern relies
    on when writing correlated events in the same unit of work.
    """

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)


class TimestampMixin:
    """Adds ``created_at`` / ``updated_at`` audit columns maintained by the database."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
