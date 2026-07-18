"""Declarative base for the identity schema.

A single ``Base`` per service isolates this context's ``MetaData`` (and therefore its Alembic
autogenerate target) from every other service.
"""

from __future__ import annotations

from athlord_persistence import build_base

Base = build_base("identity")
"""Declarative base whose tables live in the ``identity`` PostgreSQL schema."""
