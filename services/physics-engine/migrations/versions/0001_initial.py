"""Initial physics TimescaleDB schema: COM kinematics + GRF hypertables.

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

SCHEMA = "physics"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")

    op.create_table(
        "com_kinematics",
        sa.Column("analysis_id", sa.Uuid(), nullable=False),
        sa.Column("track_ref", sa.String(length=64), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("frame", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("com_x", sa.Float(), nullable=False),
        sa.Column("com_y", sa.Float(), nullable=False),
        sa.Column("com_z", sa.Float(), nullable=False),
        sa.Column("vel_x", sa.Float(), nullable=False, server_default="0"),
        sa.Column("vel_y", sa.Float(), nullable=False, server_default="0"),
        sa.Column("vel_z", sa.Float(), nullable=False, server_default="0"),
        sa.Column("acc_x", sa.Float(), nullable=False, server_default="0"),
        sa.Column("acc_y", sa.Float(), nullable=False, server_default="0"),
        sa.Column("acc_z", sa.Float(), nullable=False, server_default="0"),
        sa.Column("speed", sa.Float(), nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint("analysis_id", "track_ref", "ts", name="pk_com_kinematics"),
        schema=SCHEMA,
    )
    op.execute(
        f"SELECT create_hypertable('{SCHEMA}.com_kinematics', 'ts', "
        "chunk_time_interval => INTERVAL '1 day', if_not_exists => TRUE)"
    )

    op.create_table(
        "grf_sample",
        sa.Column("analysis_id", sa.Uuid(), nullable=False),
        sa.Column("track_ref", sa.String(length=64), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("frame", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("fx", sa.Float(), nullable=False, server_default="0"),
        sa.Column("fy", sa.Float(), nullable=False, server_default="0"),
        sa.Column("fz", sa.Float(), nullable=False, server_default="0"),
        sa.Column("magnitude", sa.Float(), nullable=False, server_default="0"),
        sa.Column("contact", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.PrimaryKeyConstraint("analysis_id", "track_ref", "ts", name="pk_grf_sample"),
        schema=SCHEMA,
    )
    op.execute(
        f"SELECT create_hypertable('{SCHEMA}.grf_sample', 'ts', "
        "chunk_time_interval => INTERVAL '1 day', if_not_exists => TRUE)"
    )

    # 100 ms downsample of COM speed/height backing the dashboard motion graphs.
    with op.get_context().autocommit_block():
        op.execute(
            f"""
            CREATE MATERIALIZED VIEW {SCHEMA}.com_kinematics_100ms
            WITH (timescaledb.continuous) AS
            SELECT
                analysis_id,
                track_ref,
                time_bucket(INTERVAL '100 milliseconds', ts) AS bucket,
                avg(speed) AS avg_speed,
                max(speed) AS max_speed,
                avg(com_z) AS avg_com_height
            FROM {SCHEMA}.com_kinematics
            GROUP BY analysis_id, track_ref, bucket
            WITH NO DATA
            """
        )

    op.execute(
        f"ALTER TABLE {SCHEMA}.com_kinematics SET ("
        "timescaledb.compress, "
        "timescaledb.compress_segmentby = 'analysis_id, track_ref')"
    )
    op.execute(
        f"SELECT add_compression_policy('{SCHEMA}.com_kinematics', INTERVAL '3 days')"
    )


def downgrade() -> None:
    op.execute(f"DROP MATERIALIZED VIEW IF EXISTS {SCHEMA}.com_kinematics_100ms")
    op.drop_table("grf_sample", schema=SCHEMA)
    op.drop_table("com_kinematics", schema=SCHEMA)
    # Schema and the timescaledb extension are intentionally retained.
