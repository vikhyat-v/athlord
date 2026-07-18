"""Schema-shape tests for the orchestrator models and pipeline vocabulary."""

from __future__ import annotations

from orchestrator.domain.pipeline import AnalysisStatus, PipelineStage, StageStatus
from orchestrator.infrastructure.db import models
from orchestrator.infrastructure.db.base import Base


def test_all_tables_registered() -> None:
    expected = {
        "orchestrator.analyses",
        "orchestrator.analysis_stages",
        "orchestrator.findings",
        "orchestrator.reports",
        "orchestrator.outbox",
        "orchestrator.inbox",
    }
    assert expected == set(Base.metadata.tables.keys())


def test_pipeline_stage_order_matches_documented_flow() -> None:
    stages = [s.value for s in PipelineStage.ordered()]
    assert stages[0] == "ingest"
    assert stages[-1] == "report"
    assert "movement_reconstruction" in stages
    assert stages.index("physics") < stages.index("biomechanics") < stages.index("agent_army")


def test_stage_is_unique_per_analysis() -> None:
    uniques = {
        tuple(sorted(c.name for c in con.columns))
        for con in models.AnalysisStage.__table__.constraints
        if con.__class__.__name__ == "UniqueConstraint"
    }
    assert ("analysis_id", "stage") in uniques


def test_inbox_primary_key_dedupes_per_consumer() -> None:
    pk_cols = [c.name for c in models.InboxEntry.__table__.primary_key.columns]
    assert pk_cols == ["message_id", "consumer"]


def test_outbox_has_publication_tracking_columns() -> None:
    cols = set(models.OutboxEntry.__table__.columns.keys())
    assert {"published_at", "attempts", "occurred_at", "event_type"} <= cols


def test_status_enums_have_terminal_states() -> None:
    assert AnalysisStatus.COMPLETED.value == "completed"
    assert StageStatus.FAILED.value == "failed"
