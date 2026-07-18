"""Initial sensor TimescaleDB schema: series catalog + samples hypertable.

Creates the ``sensor`` schema, the relational ``sensor_series`` catalog, and the
``sensor_sample`` hypertable, then adds a 1-second continuous aggregate and a compression
policy. TimescaleDB forbids creating a continuous aggregate inside a transaction, so that step
runs in an Alembic ``autocommit_block``.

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

SCHEMA = "sensor"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")

    op.create_table(
        "sensor_series",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("athlete_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_id", sa.Uuid(), nullable=True),
        sa.Column("series_type", sa.String(length=32), nullable=False),
        sa.Column("device", sa.String(length=128), nullable=False, server_default=""),
        sa.Column("unit", sa.String(length=32), nullable=False, server_default=""),
        sa.Column("sample_rate_hz", sa.Float(), nullable=False, server_default="0"),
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
        sa.PrimaryKeyConstraint("id", name="pk_sensor_series"),
        schema=SCHEMA,
    )
    op.create_index(
        "ix_sensor_series_athlete_id", "sensor_series", ["athlete_id"], schema=SCHEMA
    )
    op.create_index(
        "ix_sensor_series_analysis_id", "sensor_series", ["analysis_id"], schema=SCHEMA
    )

    op.create_table(
        "sensor_sample",
        sa.Column("series_id", sa.Uuid(), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("athlete_id", sa.Uuid(), nullable=False),
        sa.Column("analysis_id", sa.Uuid(), nullable=True),
        sa.Column("series_type", sa.String(length=32), nullable=False),
        sa.Column("value", sa.Float(), nullable=True),
        sa.Column("x", sa.Float(), nullable=True),
        sa.Column("y", sa.Float(), nullable=True),
        sa.Column("z", sa.Float(), nullable=True),
        sa.Column("quality", sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint("series_id", "ts", name="pk_sensor_sample"),
        sa.ForeignKeyConstraint(
            ["series_id"],
            [f"{SCHEMA}.sensor_series.id"],
            name="fk_sensor_sample_series_id_sensor_series",
            ondelete="CASCADE",
        ),
        schema=SCHEMA,
    )

    # Convert to a hypertable partitioned by time, with weekly chunks.
    op.execute(
        f"SELECT create_hypertable('{SCHEMA}.sensor_sample', 'ts', "
        "chunk_time_interval => INTERVAL '7 days', if_not_exists => TRUE)"
    )
    op.execute(
        f"CREATE INDEX ix_sensor_sample_series_ts ON {SCHEMA}.sensor_sample "
        "(series_id, ts DESC)"
    )
    op.execute(
        f"CREATE INDEX ix_sensor_sample_athlete_ts ON {SCHEMA}.sensor_sample "
        "(athlete_id, ts DESC)"
    )

    # 1-second downsampled continuous aggregate backing dashboard graphs. Continuous aggregate
    # creation cannot run inside a transaction, hence the autocommit block.
    with op.get_context().autocommit_block():
        op.execute(
            f"""
            CREATE MATERIALIZED VIEW {SCHEMA}.sensor_sample_1s
            WITH (timescaledb.continuous) AS
            SELECT
                series_id,
                time_bucket(INTERVAL '1 second', ts) AS bucket,
                avg(value) AS avg_value,
                min(value) AS min_value,
                max(value) AS max_value,
                count(*) AS n
            FROM {SCHEMA}.sensor_sample
            GROUP BY series_id, bucket
            WITH NO DATA
            """
        )
        op.execute(
            f"""
            SELECT add_continuous_aggregate_policy('{SCHEMA}.sensor_sample_1s',
                start_offset => INTERVAL '1 hour',
                end_offset => INTERVAL '1 minute',
                schedule_interval => INTERVAL '1 minute')
            """
        )

    # Compress chunks older than 7 days to control storage of raw high-rate signals.
    op.execute(
        f"ALTER TABLE {SCHEMA}.sensor_sample SET ("
        "timescaledb.compress, timescaledb.compress_segmentby = 'series_id')"
    )
    op.execute(
        f"SELECT add_compression_policy('{SCHEMA}.sensor_sample', INTERVAL '7 days')"
    )


def downgrade() -> None:
    op.execute(f"DROP MATERIALIZED VIEW IF EXISTS {SCHEMA}.sensor_sample_1s")
    op.drop_table("sensor_sample", schema=SCHEMA)
    op.drop_table("sensor_series", schema=SCHEMA)
    # Schema and the timescaledb extension are intentionally retained.
