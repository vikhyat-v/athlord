"""Declarative base for the physics-engine TimescaleDB schema."""

from __future__ import annotations

from athlord_persistence import build_base

Base = build_base("physics")
"""Declarative base whose tables live in the ``physics`` TimescaleDB schema."""
