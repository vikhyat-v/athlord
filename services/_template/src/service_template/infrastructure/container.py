"""Dependency-injection container (composition root helper).

Wires concrete adapters to application ports. This is the *only* place where the object graph
is assembled; the rest of the code depends on abstractions.
"""

from __future__ import annotations

from functools import cached_property

from service_template.adapters.outbound.system_clock import SystemClock
from service_template.application.get_status import GetStatusUseCase
from service_template.infrastructure.config import Settings


class Container:
    """Assembles and caches the service's object graph from :class:`Settings`."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @cached_property
    def clock(self) -> SystemClock:
        """The concrete system clock adapter."""
        return SystemClock()

    @cached_property
    def get_status_use_case(self) -> GetStatusUseCase:
        """The status use case with its dependencies injected."""
        return GetStatusUseCase(
            service_name=self._settings.service_name,
            version=self._settings.version,
            clock=self.clock,
        )
