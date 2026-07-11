"""API DTOs for requesting an analysis and receiving its explanation."""

from __future__ import annotations

from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class AnalysisProfile(str, Enum):
    """Latency/throughput profile for a run."""

    BATCH = "batch"
    NEAR_REAL_TIME = "near_real_time"


class AnalysisRequest(BaseModel):
    """Request to start an analysis over a clip (and optional aligned sensor streams)."""

    clip_id: UUID
    athlete_id: UUID
    profile: AnalysisProfile = AnalysisProfile.BATCH
    sensor_session_ids: list[UUID] = Field(default_factory=list)
    options: dict[str, str] = Field(default_factory=dict)


class AnalysisStatus(str, Enum):
    """Lifecycle status of an analysis run."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Explanation(BaseModel):
    """The Master Agent's fused, five-part causal explanation.

    Mirrors the mission's required answers. Each field is grounded in findings and evidence
    referenced by id, never free-floating prose.
    """

    analysis_id: UUID
    why: str
    how: str
    what_caused_it: str
    what_will_happen_next: str
    what_should_change: str
    finding_refs: list[UUID] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
