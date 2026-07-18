"""Persistence layer for the registry bounded context.

Owns two PostgreSQL schemas: ``registry`` (operational) and ``medical`` (restricted).
"""

from __future__ import annotations

from registry.infrastructure.db.base import MEDICAL_SCHEMA, REGISTRY_SCHEMA, Base

__all__ = ["Base", "MEDICAL_SCHEMA", "REGISTRY_SCHEMA"]
