"""Catalog of Athlord pipeline event types.

The values are the wire ``event_type`` strings. They are versioned via the envelope's
``schema_version`` field, not by renaming these members. See
``docs/architecture/03-pipeline.md`` for the full event catalog and payload semantics.
"""

from __future__ import annotations

from enum import Enum


class EventType(str, Enum):
    """Enumeration of every event emitted on the Athlord event backbone."""

    ANALYSIS_REQUESTED = "AnalysisRequested"
    VIDEO_INGESTED = "VideoIngested"
    FRAMES_EXTRACTED = "FramesExtracted"
    OBJECTS_DETECTED = "ObjectsDetected"
    POSES_ESTIMATED = "PosesEstimated"
    TRACKS_RESOLVED = "TracksResolved"
    GEOMETRY_RESOLVED = "GeometryResolved"
    MOVEMENT_RECONSTRUCTED = "MovementReconstructed"
    PHYSICS_COMPUTED = "PhysicsComputed"
    BIOMECHANICS_COMPUTED = "BiomechanicsComputed"
    AGENT_FINDINGS_READY = "AgentFindingsReady"
    KNOWLEDGE_LINKED = "KnowledgeLinked"
    EVIDENCE_RETRIEVED = "EvidenceRetrieved"
    CAUSAL_CHAIN_INFERRED = "CausalChainInferred"
    PREDICTIONS_READY = "PredictionsReady"
    EXPLANATION_COMPOSED = "ExplanationComposed"
    REPORT_GENERATED = "ReportGenerated"
    ANALYSIS_COMPLETED = "AnalysisCompleted"
    ANALYSIS_FAILED = "AnalysisFailed"

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.value
