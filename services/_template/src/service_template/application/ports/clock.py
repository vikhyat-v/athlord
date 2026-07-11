"""Example outbound port.

A trivial ``Clock`` abstraction stands in for real ports (repositories, message publishers,
external clients). Ports keep the application layer testable and framework-agnostic.
"""

from __future__ import annotations

from datetime import datetime
from typing import Protocol


class Clock(Protocol):
    """Abstraction over the system clock so use cases stay deterministic under test."""

    def now(self) -> datetime:
        """Return the current time (UTC)."""
        ...
