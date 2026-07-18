"""Pipeline vocabulary for the analysis orchestrator.

These enumerations are the domain's single source of truth for the stages of the analysis
pipeline and the lifecycle states an analysis or a stage can occupy. They mirror the flow in
``docs/architecture/03-pipeline.md`` and are persisted as strings so the schema stays portable
and new stages can be introduced without a database enum migration.
"""

from __future__ import annotations

from enum import StrEnum


class PipelineStage(StrEnum):
    """The ordered stages every analysis progresses through."""

    INGEST = "ingest"
    FRAME_EXTRACTION = "frame_extraction"
    DETECTION = "detection"
    POSE = "pose"
    TRACKING = "tracking"
    GEOMETRY = "geometry"
    MOVEMENT_RECONSTRUCTION = "movement_reconstruction"
    PHYSICS = "physics"
    BIOMECHANICS = "biomechanics"
    AGENT_ARMY = "agent_army"
    KNOWLEDGE_GRAPH = "knowledge_graph"
    REASONING = "reasoning"
    PREDICTION = "prediction"
    MASTER = "master"
    REPORT = "report"

    @classmethod
    def ordered(cls) -> list[PipelineStage]:
        """Return the stages in canonical pipeline execution order."""
        return list(cls)


class AnalysisStatus(StrEnum):
    """Lifecycle status of a whole analysis run."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class StageStatus(StrEnum):
    """Lifecycle status of an individual pipeline stage."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
