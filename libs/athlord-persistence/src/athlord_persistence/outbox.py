"""Reusable mixins implementing the transactional outbox and idempotent inbox patterns.

These guarantee "state change + event" atomicity across the event-driven pipeline
(see ADR 0006). A service writes its domain change and an :class:`OutboxEntryMixin` row in the
*same* database transaction; a separate relay publishes unpublished rows to RabbitMQ. Consumers
record handled message ids in an :class:`InboxEntryMixin` table to stay idempotent.

The mixins carry only columns — each service applies them to its own declarative base so the
tables live in that service's owned schema.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Integer, String, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column


class OutboxEntryMixin:
    """Columns for a transactional-outbox table.

    Attributes:
        id: Outbox row id.
        aggregate_type: The domain aggregate that produced the event (e.g. ``"analysis"``).
        aggregate_id: The id of that aggregate instance.
        event_type: Catalogued event type name (matches ``athlord_events`` registry).
        schema_version: Payload schema version.
        analysis_id: Correlation id tying the event to an analysis run.
        causation_id: The event id that caused this one, if any.
        payload: Event body serialized as JSON.
        occurred_at: When the fact happened.
        published_at: When the relay successfully published it (``NULL`` while pending).
        attempts: Number of publish attempts (for backoff/dead-lettering).
    """

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    aggregate_type: Mapped[str] = mapped_column(String(64), nullable=False)
    aggregate_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    event_type: Mapped[str] = mapped_column(String(128), nullable=False)
    schema_version: Mapped[str] = mapped_column(String(16), nullable=False, default="1.0")
    analysis_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    causation_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class InboxEntryMixin:
    """Columns for an idempotency (inbox) table recording handled messages.

    Attributes:
        message_id: The consumed event's unique id (primary key; a duplicate delivery collides).
        consumer: Logical consumer name, so several consumers can dedupe independently.
        event_type: Catalogued event type name.
        processed_at: When the message was successfully handled.
    """

    message_id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    consumer: Mapped[str] = mapped_column(String(128), primary_key=True)
    event_type: Mapped[str] = mapped_column(String(128), nullable=False)
    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
