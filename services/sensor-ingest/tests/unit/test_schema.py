"""Schema-shape tests for the sensor-ingest models (no live database required)."""

from __future__ import annotations

from sensor_ingest.infrastructure.db import models
from sensor_ingest.infrastructure.db.base import Base


def test_tables_registered_in_sensor_schema() -> None:
    assert set(Base.metadata.tables.keys()) == {
        "sensor.sensor_series",
        "sensor.sensor_sample",
    }


def test_sample_primary_key_includes_time_partition_column() -> None:
    pk_cols = [c.name for c in models.SensorSample.__table__.primary_key.columns]
    # TimescaleDB requires the partition column (ts) in every unique index.
    assert set(pk_cols) == {"series_id", "ts"}


def test_sample_supports_scalar_and_vector_channels() -> None:
    cols = set(models.SensorSample.__table__.columns.keys())
    assert {"value", "x", "y", "z"} <= cols


def test_series_catalog_indexed_by_athlete() -> None:
    assert models.SensorSeries.__table__.c.athlete_id.index is True
