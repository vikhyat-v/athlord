"""Declarative base for the orchestrator schema."""

from __future__ import annotations

from athlord_persistence import build_base

Base = build_base("orchestrator")
"""Declarative base whose tables live in the ``orchestrator`` PostgreSQL schema."""
