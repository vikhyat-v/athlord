"""The canonical event envelope shared by every Athlord service.

The envelope carries correlation and causation identifiers so a single analysis run can be
traced across the entire asynchronous pipeline, plus an OpenTelemetry ``trace_id`` for
distributed tracing. The ``payload`` is event-type specific and validated by the owning
service against JSON Schemas published alongside this package.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from athlord_events.registry import EventType


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EventEnvelope(BaseModel):
    """Immutable wrapper for every message on the event backbone.

    Attributes:
        event_id: Unique identifier for this specific event instance.
        event_type: The catalogued type of the event (see :class:`EventType`).
        schema_version: Semantic version of the ``payload`` schema for ``event_type``.
        occurred_at: UTC timestamp of when the fact represented by the event happened.
        analysis_id: Correlation id tying every event of one analysis run together.
        causation_id: The ``event_id`` of the event that directly caused this one, if any.
        trace_id: OpenTelemetry trace id for distributed tracing across services.
        payload: Event-type specific body, validated by the owning service.
    """

    model_config = {"frozen": True}

    event_id: UUID = Field(default_factory=uuid4)
    event_type: EventType
    schema_version: str = "1.0"
    occurred_at: datetime = Field(default_factory=_utcnow)
    analysis_id: UUID
    causation_id: UUID | None = None
    trace_id: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)

    def caused(
        self,
        event_type: EventType,
        payload: dict[str, Any] | None = None,
        *,
        schema_version: str = "1.0",
    ) -> "EventEnvelope":
        """Create a new envelope caused by this one.

        Propagates ``analysis_id`` and ``trace_id`` and sets ``causation_id`` to this
        event's id, preserving the causal chain through the pipeline.

        Args:
            event_type: The type of the newly produced event.
            payload: Optional payload for the new event.
            schema_version: Schema version of the new payload.

        Returns:
            A new :class:`EventEnvelope` linked to this one.
        """

        return EventEnvelope(
            event_type=event_type,
            schema_version=schema_version,
            analysis_id=self.analysis_id,
            causation_id=self.event_id,
            trace_id=self.trace_id,
            payload=payload or {},
        )
