"""The ``Quantity`` value object: a measured value with unit and optional uncertainty.

Scientific findings in Athlord are quantified, not asserted. Every numeric claim an engine or
agent makes is expressed as a ``Quantity`` so downstream reasoning can propagate uncertainty.
"""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator

from athlord_science_kernel.units import Unit


class Quantity(BaseModel):
    """A named scalar measurement with a unit and optional confidence interval.

    Attributes:
        name: Machine-readable name of the quantity (e.g. ``"peak_ground_reaction_force"``).
        value: The point estimate.
        unit: The SI-anchored unit of ``value``.
        ci: Optional 95% confidence interval ``[low, high]`` bounding ``value``.
    """

    model_config = {"frozen": True}

    name: str = Field(min_length=1)
    value: float
    unit: Unit
    ci: tuple[float, float] | None = None

    @model_validator(mode="after")
    def _validate_ci(self) -> "Quantity":
        if self.ci is not None:
            low, high = self.ci
            if low > high:
                raise ValueError("confidence interval low bound exceeds high bound")
            if not (low <= self.value <= high):
                raise ValueError("value must lie within its confidence interval")
        return self

    @property
    def is_uncertain(self) -> bool:
        """Whether this quantity carries an explicit uncertainty interval."""
        return self.ci is not None
