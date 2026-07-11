"""Ports: abstract interfaces the application layer depends on.

Concrete implementations live in ``adapters/outbound`` and are injected at the composition
root, satisfying the Dependency Inversion Principle.
"""

from service_template.application.ports.clock import Clock

__all__ = ["Clock"]
