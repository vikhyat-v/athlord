"""SI-anchored unit catalog used across Athlord scientific outputs.

Kept deliberately small and explicit rather than pulling a heavyweight units library, so
that serialized ``Quantity`` values are stable and framework-independent on the wire.
"""

from __future__ import annotations

from enum import Enum


class Unit(str, Enum):
    """Canonical units for quantities emitted by engines and agents."""

    # Kinematics
    METER = "m"
    METER_PER_SECOND = "m/s"
    METER_PER_SECOND_SQUARED = "m/s^2"
    RADIAN = "rad"
    RADIAN_PER_SECOND = "rad/s"
    DEGREE = "deg"

    # Kinetics
    NEWTON = "N"
    NEWTON_METER = "N*m"
    KILOGRAM = "kg"
    KILOGRAM_METER_PER_SECOND = "kg*m/s"
    JOULE = "J"
    WATT = "W"

    # Physiology / bioenergetics
    BEATS_PER_MINUTE = "bpm"
    MILLILITER_O2_PER_KG_MIN = "mlO2/kg/min"
    MILLIMOLE_PER_LITER = "mmol/L"

    # Dimensionless / time
    FRACTION = "fraction"
    COUNT = "count"
    SECOND = "s"
    MILLISECOND = "ms"

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.value
