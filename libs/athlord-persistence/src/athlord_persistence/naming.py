"""Deterministic constraint naming for all Athlord relational schemas.

Alembic autogeneration and hand-written migrations both rely on stable, predictable
constraint names. Applying a single naming convention across every service means indexes,
foreign keys, and unique/check/primary-key constraints are named identically everywhere,
which keeps migrations diffable and downgrade paths reliable.
"""

from __future__ import annotations

from typing import Final

NAMING_CONVENTION: Final[dict[str, str]] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}
"""SQLAlchemy ``MetaData.naming_convention`` shared by every service's declarative base."""
