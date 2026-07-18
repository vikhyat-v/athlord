"""SQLAlchemy models for the physics-engine time-series store (TimescaleDB).

Two hypertables hold the per-frame outputs of Newtonian analysis:

* ``com_kinematics`` — centre-of-mass position, velocity, and acceleration per tracked entity.
* ``grf_sample`` — ground reaction force components and magnitude.

Both are partitioned by ``ts`` and keyed by ``(analysis_id, track_ref, ts)`` so an athlete's
trace within one analysis is a contiguous, index-ordered range.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from physics_engine.infrastructure.db.base import Base


class ComKinematics(Base):
    """Per-frame centre-of-mass kinematics for one tracked entity.

    Attributes:
        analysis_id: Owning analysis (logical reference to the orchestrator).
        track_ref: Stable per-analysis track identifier (athlete/ball).
        ts: Frame timestamp (hypertable partition column).
        frame: Source frame index for alignment with video.
        com_x: Centre-of-mass X position (m, world frame).
        com_y: Centre-of-mass Y position (m).
        com_z: Centre-of-mass height Z (m).
        vel_x: Velocity X (m/s).
        vel_y: Velocity Y (m/s).
        vel_z: Velocity Z (m/s).
        acc_x: Acceleration X (m/s^2).
        acc_y: Acceleration Y (m/s^2).
        acc_z: Acceleration Z (m/s^2).
        speed: Scalar speed magnitude (m/s), promoted for fast querying.
    """

    __tablename__ = "com_kinematics"

    analysis_id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    track_ref: Mapped[str] = mapped_column(String(64), primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    frame: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    com_x: Mapped[float] = mapped_column(Float, nullable=False)
    com_y: Mapped[float] = mapped_column(Float, nullable=False)
    com_z: Mapped[float] = mapped_column(Float, nullable=False)
    vel_x: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    vel_y: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    vel_z: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    acc_x: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    acc_y: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    acc_z: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    speed: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class GrfSample(Base):
    """Per-frame ground reaction force for one tracked entity.

    Attributes:
        analysis_id: Owning analysis.
        track_ref: Stable per-analysis track identifier.
        ts: Frame timestamp (hypertable partition column).
        frame: Source frame index.
        fx: GRF X component (N).
        fy: GRF Y component (N).
        fz: Vertical GRF component (N).
        magnitude: Resultant GRF magnitude (N).
        contact: Whether the entity is in ground contact this frame.
    """

    __tablename__ = "grf_sample"

    analysis_id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    track_ref: Mapped[str] = mapped_column(String(64), primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    frame: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    fx: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fy: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fz: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    magnitude: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    contact: Mapped[bool] = mapped_column(nullable=False, default=False)
