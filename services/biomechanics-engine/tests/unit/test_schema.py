"""Schema-shape tests for the biomechanics-engine models (no live database required)."""

from __future__ import annotations

from biomechanics_engine.infrastructure.db import models
from biomechanics_engine.infrastructure.db.base import Base


def test_table_registered_in_biomechanics_schema() -> None:
    assert set(Base.metadata.tables.keys()) == {"biomechanics.joint_kinematics"}


def test_joint_kinematics_key_includes_joint_and_time() -> None:
    pk_cols = [c.name for c in models.JointKinematics.__table__.primary_key.columns]
    assert set(pk_cols) == {"analysis_id", "track_ref", "joint", "ts"}


def test_joint_kinematics_captures_angle_velocity_moment() -> None:
    cols = set(models.JointKinematics.__table__.columns.keys())
    assert {"angle_deg", "ang_vel_dps", "moment_nm", "power_w"} <= cols
