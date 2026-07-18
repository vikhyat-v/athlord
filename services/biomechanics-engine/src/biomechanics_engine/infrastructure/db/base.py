"""Declarative base for the biomechanics-engine TimescaleDB schema."""

from __future__ import annotations

from athlord_persistence import build_base

Base = build_base("biomechanics")
"""Declarative base whose tables live in the ``biomechanics`` TimescaleDB schema."""
