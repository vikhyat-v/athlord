"""Declarative base for the sensor-ingest TimescaleDB schema."""

from __future__ import annotations

from athlord_persistence import build_base

Base = build_base("sensor")
"""Declarative base whose tables live in the ``sensor`` TimescaleDB schema."""
