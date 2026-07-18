"""SQLAlchemy models for the sensor time-series store (TimescaleDB).

Two tables model the raw wearable/IMU/force-plate data:

* ``sensor_series`` — a small relational catalog describing each stream (one row per
  athlete/analysis/series-type/device).
* ``sensor_sample`` — the high-volume TimescaleDB **hypertable** holding individual readings,
  partitioned by time. Vector channels (accelerometer, gyroscope, GPS velocity) use the
  ``x``/``y``/``z`` columns; scalar channels (heart rate, single-axis force) use ``value``.

The hypertable conversion, continuous aggregate, and compression policy are applied in the
Alembic migration because they are TimescaleDB DDL with no SQLAlchemy equivalent.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from athlord_persistence import TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from sensor_ingest.infrastructure.db.base import Base


class SensorSeries(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Catalog entry describing one homogeneous stream of sensor samples.

    Attributes:
        athlete_id: Athlete the stream belongs to (logical reference to registry).
        analysis_id: Analysis the stream was captured for (logical reference; optional).
        series_type: Kind of signal (``"hr"``, ``"hrv"``, ``"gps"``, ``"accel"``, ``"gyro"``,
            ``"force_plate"``, ``"emg"``).
        device: Device/model identifier that produced the stream.
        unit: SI-anchored unit string for the readings (e.g. ``"bpm"``, ``"m/s^2"``).
        sample_rate_hz: Nominal sampling rate in hertz.
    """

    __tablename__ = "sensor_series"

    athlete_id: Mapped[uuid.UUID] = mapped_column(nullable=False, index=True)
    analysis_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True, index=True)
    series_type: Mapped[str] = mapped_column(String(32), nullable=False)
    device: Mapped[str] = mapped_column(String(128), nullable=False, default="")
    unit: Mapped[str] = mapped_column(String(32), nullable=False, default="")
    sample_rate_hz: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class SensorSample(Base):
    """A single sensor reading in the ``sensor_sample`` hypertable.

    The primary key is composite ``(series_id, ts)`` because TimescaleDB requires the time
    partitioning column to participate in every unique index.

    Attributes:
        series_id: Owning :class:`SensorSeries` (foreign key into the relational catalog).
        ts: Reading timestamp (the hypertable partition column).
        athlete_id: Denormalized athlete id for partition-pruned queries without a join.
        analysis_id: Denormalized analysis id (optional).
        series_type: Denormalized series type for fast filtering.
        value: Scalar reading (used by single-valued channels).
        x: Vector component X (used by multi-axis channels).
        y: Vector component Y.
        z: Vector component Z.
        quality: Optional per-sample quality/confidence in ``[0, 1]``.
    """

    __tablename__ = "sensor_sample"

    series_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sensor_series.id", ondelete="CASCADE"), primary_key=True
    )
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    athlete_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    analysis_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    series_type: Mapped[str] = mapped_column(String(32), nullable=False)
    value: Mapped[float | None] = mapped_column(Float, nullable=True)
    x: Mapped[float | None] = mapped_column(Float, nullable=True)
    y: Mapped[float | None] = mapped_column(Float, nullable=True)
    z: Mapped[float | None] = mapped_column(Float, nullable=True)
    quality: Mapped[float | None] = mapped_column(Float, nullable=True)
