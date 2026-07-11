"""Consistent observability helpers for every Athlord service.

Provides structured JSON logging bound to the current ``analysis_id`` / ``trace_id`` so telemetry
is uniform and correlatable across the asynchronous pipeline.
"""

from athlord_observability.logging import configure_logging, get_logger

__all__ = ["configure_logging", "get_logger"]
__version__ = "0.1.0"
