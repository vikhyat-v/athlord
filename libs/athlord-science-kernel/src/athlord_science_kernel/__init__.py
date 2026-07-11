"""Shared scientific primitives for Athlord engines and agents.

Provides SI-anchored units, a ``Quantity`` value object with uncertainty, and common
coordinate/vector primitives so every service speaks the same measurement language.
"""

from athlord_science_kernel.quantity import Quantity
from athlord_science_kernel.units import Unit
from athlord_science_kernel.vectors import Vector3

__all__ = ["Quantity", "Unit", "Vector3"]
__version__ = "0.1.0"
