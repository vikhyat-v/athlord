"""Schema-shape tests for the physics-engine models (no live database required)."""

from __future__ import annotations

from physics_engine.infrastructure.db import models
from physics_engine.infrastructure.db.base import Base


def test_tables_registered_in_physics_schema() -> None:
    assert set(Base.metadata.tables.keys()) == {
        "physics.com_kinematics",
        "physics.grf_sample",
    }


def test_kinematics_key_is_analysis_track_time() -> None:
    pk_cols = [c.name for c in models.ComKinematics.__table__.primary_key.columns]
    assert set(pk_cols) == {"analysis_id", "track_ref", "ts"}


def test_com_kinematics_has_full_state_vector() -> None:
    cols = set(models.ComKinematics.__table__.columns.keys())
    assert {"com_x", "com_y", "com_z", "vel_x", "acc_x", "speed"} <= cols


def test_grf_has_vertical_component_and_contact_flag() -> None:
    cols = set(models.GrfSample.__table__.columns.keys())
    assert {"fz", "magnitude", "contact"} <= cols
