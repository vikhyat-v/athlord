"""Concrete :class:`Clock` implementation backed by the system clock."""

from __future__ import annotations

from datetime import datetime, timezone

from service_template.application.ports.clock import Clock


class SystemClock(Clock):
    """A :class:`Clock` that returns the real wall-clock time in UTC."""

    def now(self) -> datetime:
        """Return the current UTC time."""
        return datetime.now(timezone.utc)
