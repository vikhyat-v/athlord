"""Example use case: report service status.

Use cases orchestrate domain logic and ports. They contain no framework code and receive all
dependencies via the constructor (Dependency Injection).
"""

from __future__ import annotations

from service_template.application.ports.clock import Clock
from service_template.domain.service_status import Health, ServiceStatus


class GetStatusUseCase:
    """Return the current :class:`ServiceStatus` for the service."""

    def __init__(self, service_name: str, version: str, clock: Clock) -> None:
        self._service_name = service_name
        self._version = version
        self._clock = clock

    def execute(self) -> ServiceStatus:
        """Compute and return the service status.

        Returns:
            A :class:`ServiceStatus` describing the service's current health.
        """

        # Real services would probe dependencies here via injected ports.
        _ = self._clock.now()
        return ServiceStatus(
            service=self._service_name,
            version=self._version,
            health=Health.OK,
        )
