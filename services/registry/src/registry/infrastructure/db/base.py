"""Declarative base for the registry service.

The base's default schema is ``registry``. Medical models override their schema to
``medical`` via ``__table_args__`` so both schemas share one ``MetaData`` (and one Alembic
history) while remaining physically and access-wise separated.
"""

from __future__ import annotations

from athlord_persistence import build_base

REGISTRY_SCHEMA = "registry"
MEDICAL_SCHEMA = "medical"

Base = build_base(REGISTRY_SCHEMA)
"""Declarative base; tables default to the ``registry`` schema."""
