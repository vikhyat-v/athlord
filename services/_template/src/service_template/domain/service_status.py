"""Example domain value object.

Replace with the real entities/value objects/domain services of your bounded context. The
only rule: this module imports nothing from FastAPI, ORMs, drivers, or other frameworks.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Health(str, Enum):
    """Coarse health state of the service's domain."""

    OK = "ok"
    DEGRADED = "degraded"


@dataclass(frozen=True, slots=True)
class ServiceStatus:
    """Immutable snapshot of the service's operational status."""

    service: str
    version: str
    health: Health

    @property
    def is_healthy(self) -> bool:
        """Whether the service reports a fully healthy domain state."""
        return self.health is Health.OK
