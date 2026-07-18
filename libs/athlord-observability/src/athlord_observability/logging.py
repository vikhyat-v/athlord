"""Structured JSON logging for Athlord services.

Emits one JSON object per log line with a stable schema, making logs trivially ingestible by
Loki/ELK and correlatable via ``analysis_id`` and ``trace_id``. Kept dependency-free (stdlib
only) so every service, however lightweight, can adopt it.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any


class _JsonFormatter(logging.Formatter):
    """Format log records as single-line JSON objects with a stable schema."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key in ("analysis_id", "trace_id", "service"):
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging(service: str, level: int = logging.INFO) -> None:
    """Configure root logging to emit structured JSON to stdout.

    Args:
        service: The service name, attached to every record for filtering.
        level: The minimum log level to emit.
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(_JsonFormatter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
    logging.LoggerAdapter(root, {"service": service})
    root.info("logging configured", extra={"service": service})


def get_logger(name: str, **context: Any) -> logging.LoggerAdapter[logging.Logger]:
    """Return a logger adapter that binds ``context`` (e.g. analysis_id) to every record.

    Args:
        name: Logger name, typically ``__name__``.
        **context: Key/value pairs bound to each emitted record.

    Returns:
        A :class:`logging.LoggerAdapter` carrying the bound context.
    """
    return logging.LoggerAdapter(logging.getLogger(name), dict(context))
