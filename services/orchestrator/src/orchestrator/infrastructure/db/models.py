"""SQLAlchemy models for the analysis orchestrator bounded context.

The orchestrator is the saga coordinator for the pipeline. It persists:

* ``analyses`` — one row per analysis run, with reproducibility metadata.
* ``analysis_stages`` — per-stage saga state (status, attempts, timings).
* ``findings`` — the structured ``Finding`` records emitted by the scientific agents.
* ``reports`` — pointers to generated report artifacts.
* ``outbox`` — the transactional-outbox table (ADR 0006) for reliable event publishing.
* ``inbox`` — the idempotency table that dedupes consumed events.

Cross-service identifiers (clip, athlete, organization) are stored as plain indexed UUIDs, not
foreign keys, because those aggregates are owned by other services.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from athlord_persistence import (
    InboxEntryMixin,
    OutboxEntryMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)
from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from orchestrator.domain.pipeline import AnalysisStatus, StageStatus
from orchestrator.infrastructure.db.base import Base


class Analysis(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A single end-to-end analysis run over one clip.

    Attributes:
        clip_id: Source clip (logical reference to the registry context).
        athlete_id: Focal athlete (logical reference to the registry context).
        organization_id: Owning organization (logical reference to identity).
        profile: Named analysis preset controlling which stages/agents run.
        status: Overall lifecycle status.
        requested_by: User that requested the analysis (logical reference to identity).
        version_refs: Dataset/model/config/code versions pinning reproducibility.
        config_hash: Hash of the effective configuration for cache/repro keys.
        error: Failure detail when ``status`` is ``failed``.
        completed_at: When the run reached a terminal state.
        stages: Per-stage saga state.
        findings: Structured findings produced during the run.
        reports: Generated reports.
    """

    __tablename__ = "analyses"

    clip_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    athlete_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True, index=True)
    organization_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    profile: Mapped[str] = mapped_column(String(64), nullable=False, default="default")
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=AnalysisStatus.PENDING.value
    )
    requested_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    version_refs: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    config_hash: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    stages: Mapped[list[AnalysisStage]] = relationship(
        back_populates="analysis", cascade="all, delete-orphan"
    )
    findings: Mapped[list[Finding]] = relationship(
        back_populates="analysis", cascade="all, delete-orphan"
    )
    reports: Mapped[list[Report]] = relationship(
        back_populates="analysis", cascade="all, delete-orphan"
    )


class AnalysisStage(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Saga state for one stage of one analysis.

    A unique constraint on ``(analysis_id, stage)`` guarantees exactly one row per stage per
    run, which the idempotent stage transitions rely on.

    Attributes:
        analysis_id: Parent analysis.
        stage: Pipeline stage name (see :class:`~orchestrator.domain.pipeline.PipelineStage`).
        status: Stage lifecycle status.
        attempt: Retry counter.
        started_at: When the stage began.
        finished_at: When the stage ended.
        error: Failure detail when ``status`` is ``failed``.
        metrics: Stage metrics (durations, counts, model versions) as JSON.
        analysis: The parent analysis.
    """

    __tablename__ = "analysis_stages"
    __table_args__ = (
        UniqueConstraint("analysis_id", "stage", name="uq_analysis_stages_analysis_id_stage"),
    )

    analysis_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    stage: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=StageStatus.PENDING.value
    )
    attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    metrics: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    analysis: Mapped[Analysis] = relationship(back_populates="stages")


class Finding(Base, UUIDPrimaryKeyMixin):
    """A structured scientific finding produced by an agent during an analysis.

    The full ``athlord_contracts.Finding`` contract is stored verbatim in ``payload``; the
    promoted columns exist for fast filtering and indexing without unpacking JSON.

    Attributes:
        analysis_id: Parent analysis.
        domain: Scientific domain that produced the finding (e.g. ``"physiology"``).
        subject_ref: Timeline/movement/joint reference the finding is about.
        confidence: Agent confidence in ``[0, 1]``.
        time_start_ms: Start of the applicable time span.
        time_end_ms: End of the applicable time span.
        claim: Concise natural-language claim.
        payload: The complete serialized ``Finding`` contract.
        created_at: When the finding was persisted.
        analysis: The parent analysis.
    """

    __tablename__ = "findings"

    analysis_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    domain: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    subject_ref: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    time_start_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    time_end_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    claim: Mapped[str] = mapped_column(Text, nullable=False, default="")
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default="now()"
    )

    analysis: Mapped[Analysis] = relationship(back_populates="findings")


class Report(Base, UUIDPrimaryKeyMixin):
    """A pointer to a generated report artifact stored in object storage.

    Attributes:
        analysis_id: Parent analysis.
        type: Report type (``"movement"``, ``"fatigue"``, ``"tactical"``, ...).
        format: Rendered format (``"pdf"``, ``"html"``, ``"json"``).
        doc_uri: Object-storage URI of the artifact.
        created_at: When the report was produced.
        analysis: The parent analysis.
    """

    __tablename__ = "reports"

    analysis_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type: Mapped[str] = mapped_column(String(48), nullable=False)
    format: Mapped[str] = mapped_column(String(16), nullable=False, default="pdf")
    doc_uri: Mapped[str] = mapped_column(String(1024), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default="now()"
    )

    analysis: Mapped[Analysis] = relationship(back_populates="reports")


class OutboxEntry(Base, OutboxEntryMixin):
    """Transactional-outbox row; written in the same tx as the state change it announces."""

    __tablename__ = "outbox"


class InboxEntry(Base, InboxEntryMixin):
    """Idempotency row recording an already-processed inbound event."""

    __tablename__ = "inbox"
