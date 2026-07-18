"""Declarative base for the rag-evidence corpus catalog (schema ``rag``)."""

from __future__ import annotations

from athlord_persistence import build_base

Base = build_base("rag")
"""Declarative base whose tables live in the ``rag`` PostgreSQL schema."""
