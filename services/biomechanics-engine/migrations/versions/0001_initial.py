"""Initial biomechanics TimescaleDB schema: joint kinematics hypertable.

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-11
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SCHEMA = "biomechanics"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")

    op.create_table(
        "joint_kinematics",
        sa.Column("analysis_id", sa.Uuid(), nullable=False),
        sa.Column("track_ref", sa.String(length=64), nullable=False),
        sa.Column("joint", sa.String(length=32), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("frame", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("side", sa.String(length=8), nullable=False, server_default="axial"),
        sa.Column("angle_deg", sa.Float(), nullable=False),
        sa.Column("ang_vel_dps", sa.Float(), nullable=False, server_default="0"),
        sa.Column("ang_acc_dps2", sa.Float(), nullable=False, server_default="0"),
        sa.Column("moment_nm", sa.Float(), nullable=False, server_default="0"),
        sa.Column("power_w", sa.Float(), nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint(
            "analysis_id", "track_ref", "joint", "ts", name="pk_joint_kinematics"
        ),
        schema=SCHEMA,
    )
    op.execute(
        f"SELECT create_hypertable('{SCHEMA}.joint_kinematics', 'ts', "
        "chunk_time_interval => INTERVAL '1 day', if_not_exists => TRUE)"
    )

    # 100 ms downsample per joint backing the dashboard joint-angle graphs.
    with op.get_context().autocommit_block():
        op.execute(
            f"""
            CREATE MATERIALIZED VIEW {SCHEMA}.joint_kinematics_100ms
            WITH (timescaledb.continuous) AS
            SELECT
                analysis_id,
                track_ref,
                joint,
                time_bucket(INTERVAL '100 milliseconds', ts) AS bucket,
                avg(angle_deg) AS avg_angle_deg,
                max(abs(ang_vel_dps)) AS peak_ang_vel_dps,
                max(abs(moment_nm)) AS peak_moment_nm
            FROM {SCHEMA}.joint_kinematics
            GROUP BY analysis_id, track_ref, joint, bucket
            WITH NO DATA
            """
        )

    op.execute(
        f"ALTER TABLE {SCHEMA}.joint_kinematics SET ("
        "timescaledb.compress, "
        "timescaledb.compress_segmentby = 'analysis_id, track_ref, joint')"
    )
    op.execute(
        f"SELECT add_compression_policy('{SCHEMA}.joint_kinematics', INTERVAL '3 days')"
    )


def downgrade() -> None:
    op.execute(f"DROP MATERIALIZED VIEW IF EXISTS {SCHEMA}.joint_kinematics_100ms")
    op.drop_table("joint_kinematics", schema=SCHEMA)
    # Schema and the timescaledb extension are intentionally retained.
