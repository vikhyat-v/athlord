"""Initial orchestrator schema: analyses, stages, findings, reports, outbox, inbox.

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-11
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SCHEMA = "orchestrator"


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    ]


def _jsonb(name: str) -> sa.Column:
    return sa.Column(
        name, postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
    )


def upgrade() -> None:
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")

    op.create_table(
        "analyses",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("clip_id", sa.Uuid(), nullable=False),
        sa.Column("athlete_id", sa.Uuid(), nullable=True),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("profile", sa.String(length=64), nullable=False, server_default="default"),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("requested_by", sa.Uuid(), nullable=True),
        _jsonb("version_refs"),
        sa.Column("config_hash", sa.String(length=64), nullable=False, server_default=""),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_analyses"),
        schema=SCHEMA,
    )
    op.create_index("ix_analyses_clip_id", "analyses", ["clip_id"], schema=SCHEMA)
    op.create_index("ix_analyses_athlete_id", "analyses", ["athlete_id"], schema=SCHEMA)
    op.create_index(
        "ix_analyses_organization_id", "analyses", ["organization_id"], schema=SCHEMA
    )

    op.create_table(
        "analysis_stages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("analysis_id", sa.Uuid(), nullable=False),
        sa.Column("stage", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("attempt", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        _jsonb("metrics"),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_analysis_stages"),
        sa.ForeignKeyConstraint(
            ["analysis_id"],
            [f"{SCHEMA}.analyses.id"],
            name="fk_analysis_stages_analysis_id_analyses",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "analysis_id", "stage", name="uq_analysis_stages_analysis_id_stage"
        ),
        schema=SCHEMA,
    )
    op.create_index(
        "ix_analysis_stages_analysis_id", "analysis_stages", ["analysis_id"], schema=SCHEMA
    )

    op.create_table(
        "findings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("analysis_id", sa.Uuid(), nullable=False),
        sa.Column("domain", sa.String(length=48), nullable=False),
        sa.Column("subject_ref", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0"),
        sa.Column("time_start_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("time_end_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("claim", sa.Text(), nullable=False, server_default=""),
        _jsonb("payload"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_findings"),
        sa.ForeignKeyConstraint(
            ["analysis_id"],
            [f"{SCHEMA}.analyses.id"],
            name="fk_findings_analysis_id_analyses",
            ondelete="CASCADE",
        ),
        schema=SCHEMA,
    )
    op.create_index("ix_findings_analysis_id", "findings", ["analysis_id"], schema=SCHEMA)
    op.create_index("ix_findings_domain", "findings", ["domain"], schema=SCHEMA)

    op.create_table(
        "reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("analysis_id", sa.Uuid(), nullable=False),
        sa.Column("type", sa.String(length=48), nullable=False),
        sa.Column("format", sa.String(length=16), nullable=False, server_default="pdf"),
        sa.Column("doc_uri", sa.String(length=1024), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_reports"),
        sa.ForeignKeyConstraint(
            ["analysis_id"],
            [f"{SCHEMA}.analyses.id"],
            name="fk_reports_analysis_id_analyses",
            ondelete="CASCADE",
        ),
        schema=SCHEMA,
    )
    op.create_index("ix_reports_analysis_id", "reports", ["analysis_id"], schema=SCHEMA)

    op.create_table(
        "outbox",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("aggregate_type", sa.String(length=64), nullable=False),
        sa.Column("aggregate_id", sa.Uuid(), nullable=False),
        sa.Column("event_type", sa.String(length=128), nullable=False),
        sa.Column("schema_version", sa.String(length=16), nullable=False, server_default="1.0"),
        sa.Column("analysis_id", sa.Uuid(), nullable=True),
        sa.Column("causation_id", sa.Uuid(), nullable=True),
        _jsonb("payload"),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint("id", name="pk_outbox"),
        schema=SCHEMA,
    )
    # Partial index the relay polls: only rows still awaiting publication, oldest first.
    op.execute(
        f"CREATE INDEX ix_outbox_unpublished ON {SCHEMA}.outbox (occurred_at) "
        "WHERE published_at IS NULL"
    )

    op.create_table(
        "inbox",
        sa.Column("message_id", sa.Uuid(), nullable=False),
        sa.Column("consumer", sa.String(length=128), nullable=False),
        sa.Column("event_type", sa.String(length=128), nullable=False),
        sa.Column(
            "processed_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("message_id", "consumer", name="pk_inbox"),
        schema=SCHEMA,
    )


def downgrade() -> None:
    op.drop_table("inbox", schema=SCHEMA)
    op.execute(f"DROP INDEX IF EXISTS {SCHEMA}.ix_outbox_unpublished")
    op.drop_table("outbox", schema=SCHEMA)
    op.drop_table("reports", schema=SCHEMA)
    op.drop_table("findings", schema=SCHEMA)
    op.drop_table("analysis_stages", schema=SCHEMA)
    op.drop_table("analyses", schema=SCHEMA)
    # Schema retained: the Alembic version table lives in it.
