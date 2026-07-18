"""Initial registry schema (teams/athletes/matches/clips) + medical schema.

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

REGISTRY = "registry"
MEDICAL = "medical"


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


def upgrade() -> None:
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {REGISTRY}")
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {MEDICAL}")

    op.create_table(
        "teams",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("sport", sa.String(length=64), nullable=False),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_teams"),
        schema=REGISTRY,
    )
    op.create_index("ix_teams_organization_id", "teams", ["organization_id"], schema=REGISTRY)

    op.create_table(
        "athletes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("team_id", sa.Uuid(), nullable=False),
        sa.Column("external_ref", sa.String(length=128), nullable=True),
        sa.Column("given_name", sa.String(length=100), nullable=False),
        sa.Column("family_name", sa.String(length=100), nullable=False),
        sa.Column("dob", sa.Date(), nullable=True),
        sa.Column("sex", sa.String(length=16), nullable=False, server_default="unspecified"),
        sa.Column("position", sa.String(length=64), nullable=False, server_default=""),
        sa.Column(
            "dominant_side", sa.String(length=16), nullable=False, server_default="right"
        ),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_athletes"),
        sa.ForeignKeyConstraint(
            ["team_id"],
            [f"{REGISTRY}.teams.id"],
            name="fk_athletes_team_id_teams",
            ondelete="RESTRICT",
        ),
        schema=REGISTRY,
    )
    op.create_index("ix_athletes_team_id", "athletes", ["team_id"], schema=REGISTRY)

    op.create_table(
        "athlete_profiles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("athlete_id", sa.Uuid(), nullable=False),
        sa.Column("effective_from", sa.DateTime(timezone=True), nullable=False),
        sa.Column("height_cm", sa.Float(), nullable=False),
        sa.Column("mass_kg", sa.Float(), nullable=False),
        sa.Column("wingspan_cm", sa.Float(), nullable=True),
        sa.Column(
            "baselines", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_athlete_profiles"),
        sa.ForeignKeyConstraint(
            ["athlete_id"],
            [f"{REGISTRY}.athletes.id"],
            name="fk_athlete_profiles_athlete_id_athletes",
            ondelete="CASCADE",
        ),
        schema=REGISTRY,
    )
    op.create_index(
        "ix_athlete_profiles_athlete_id", "athlete_profiles", ["athlete_id"], schema=REGISTRY
    )

    op.create_table(
        "matches",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("team_id", sa.Uuid(), nullable=False),
        sa.Column("kickoff", sa.DateTime(timezone=True), nullable=False),
        sa.Column("opponent", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("competition", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("venue", sa.String(length=200), nullable=False, server_default=""),
        sa.Column(
            "conditions", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_matches"),
        sa.ForeignKeyConstraint(
            ["team_id"],
            [f"{REGISTRY}.teams.id"],
            name="fk_matches_team_id_teams",
            ondelete="CASCADE",
        ),
        schema=REGISTRY,
    )
    op.create_index("ix_matches_team_id", "matches", ["team_id"], schema=REGISTRY)

    op.create_table(
        "clips",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("match_id", sa.Uuid(), nullable=True),
        sa.Column("athlete_id", sa.Uuid(), nullable=True),
        sa.Column("video_uri", sa.String(length=1024), nullable=False),
        sa.Column("storage_key", sa.String(length=1024), nullable=False, server_default=""),
        sa.Column("fps", sa.Float(), nullable=False, server_default="0"),
        sa.Column("duration_s", sa.Float(), nullable=False, server_default="0"),
        sa.Column("width", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("height", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "source_type", sa.String(length=32), nullable=False, server_default="broadcast"
        ),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_clips"),
        sa.ForeignKeyConstraint(
            ["match_id"],
            [f"{REGISTRY}.matches.id"],
            name="fk_clips_match_id_matches",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["athlete_id"],
            [f"{REGISTRY}.athletes.id"],
            name="fk_clips_athlete_id_athletes",
            ondelete="SET NULL",
        ),
        schema=REGISTRY,
    )
    op.create_index("ix_clips_match_id", "clips", ["match_id"], schema=REGISTRY)
    op.create_index("ix_clips_athlete_id", "clips", ["athlete_id"], schema=REGISTRY)

    op.create_table(
        "medical_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("athlete_id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("severity", sa.String(length=32), nullable=False, server_default="info"),
        sa.Column(
            "data", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")
        ),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("recorded_by", sa.Uuid(), nullable=True),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_medical_records"),
        sa.ForeignKeyConstraint(
            ["athlete_id"],
            [f"{REGISTRY}.athletes.id"],
            name="fk_medical_records_athlete_id_athletes",
            ondelete="CASCADE",
        ),
        schema=MEDICAL,
    )
    op.create_index(
        "ix_medical_records_athlete_id", "medical_records", ["athlete_id"], schema=MEDICAL
    )

    op.create_table(
        "injuries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("athlete_id", sa.Uuid(), nullable=False),
        sa.Column("body_region", sa.String(length=64), nullable=False),
        sa.Column("diagnosis", sa.String(length=500), nullable=False, server_default=""),
        sa.Column(
            "mechanism", sa.String(length=32), nullable=False, server_default="non-contact"
        ),
        sa.Column("severity", sa.String(length=32), nullable=False, server_default="minor"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        sa.Column("onset_date", sa.Date(), nullable=False),
        sa.Column("resolved_date", sa.Date(), nullable=True),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_injuries"),
        sa.ForeignKeyConstraint(
            ["athlete_id"],
            [f"{REGISTRY}.athletes.id"],
            name="fk_injuries_athlete_id_athletes",
            ondelete="CASCADE",
        ),
        schema=MEDICAL,
    )
    op.create_index("ix_injuries_athlete_id", "injuries", ["athlete_id"], schema=MEDICAL)


def downgrade() -> None:
    op.drop_table("injuries", schema=MEDICAL)
    op.drop_table("medical_records", schema=MEDICAL)
    op.drop_table("clips", schema=REGISTRY)
    op.drop_table("matches", schema=REGISTRY)
    op.drop_table("athlete_profiles", schema=REGISTRY)
    op.drop_table("athletes", schema=REGISTRY)
    op.drop_table("teams", schema=REGISTRY)
    # Schemas are left in place; the Alembic version table lives in the ``registry`` schema.
