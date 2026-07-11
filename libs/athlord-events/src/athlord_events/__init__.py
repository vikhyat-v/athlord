"""Athlord event backbone contracts (Published Language for the EDA pipeline).

This package is the single source of truth for the event envelope and the catalog of
event types exchanged over RabbitMQ. Every producer and consumer imports from here so
that contracts never drift between services.
"""

from athlord_events.envelope import EventEnvelope
from athlord_events.registry import EventType

__all__ = ["EventEnvelope", "EventType"]
__version__ = "0.1.0"
