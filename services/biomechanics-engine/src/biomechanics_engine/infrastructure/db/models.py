"""SQLAlchemy models for the biomechanics-engine time-series store (TimescaleDB).

``joint_kinematics`` holds per-frame, per-joint angular state (flexion angle, angular
velocity/acceleration, and net internal moment). It is keyed by
``(analysis_id, track_ref, joint, ts)`` so each joint's trace within an analysis is a
contiguous, index-ordered range and the partition column (``ts``) participates in the key.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from biomechanics_engine.infrastructure.db.base import Base


class JointKinematics(Base):
    """Per-frame angular kinematics for a single joint of a tracked athlete.

    Attributes:
        analysis_id: Owning analysis (logical reference to the orchestrator).
        track_ref: Stable per-analysis athlete track identifier.
        joint: Joint name (``"hip"``, ``"knee"``, ``"ankle"``, ``"shoulder"``, ...).
        ts: Frame timestamp (hypertable partition column).
        frame: Source frame index for video alignment.
        side: Body side (``"left"`` / ``"right"`` / ``"axial"``).
        angle_deg: Joint angle in degrees (e.g. knee flexion).
        ang_vel_dps: Angular velocity in degrees/second.
        ang_acc_dps2: Angular acceleration in degrees/second^2.
        moment_nm: Net internal joint moment in newton-metres.
        power_w: Joint power in watts (moment × angular velocity).
    """

    __tablename__ = "joint_kinematics"

    analysis_id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    track_ref: Mapped[str] = mapped_column(String(64), primary_key=True)
    joint: Mapped[str] = mapped_column(String(32), primary_key=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    frame: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    side: Mapped[str] = mapped_column(String(8), nullable=False, default="axial")
    angle_deg: Mapped[float] = mapped_column(Float, nullable=False)
    ang_vel_dps: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    ang_acc_dps2: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    moment_nm: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    power_w: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
