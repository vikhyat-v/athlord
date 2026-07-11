"""Unit tests for scientific primitives."""

import pytest

from athlord_science_kernel import Quantity, Unit, Vector3


def test_quantity_accepts_value_within_ci() -> None:
    q = Quantity(name="grf", value=2200.0, unit=Unit.NEWTON, ci=(2000.0, 2400.0))
    assert q.is_uncertain
    assert q.unit is Unit.NEWTON


def test_quantity_rejects_value_outside_ci() -> None:
    with pytest.raises(ValueError):
        Quantity(name="grf", value=3000.0, unit=Unit.NEWTON, ci=(2000.0, 2400.0))


def test_vector3_magnitude() -> None:
    assert Vector3(3.0, 4.0, 0.0).magnitude == pytest.approx(5.0)
