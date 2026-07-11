"""Unit tests for the Finding contract."""

import pytest

from athlord_contracts import Finding, TimeSpan
from athlord_science_kernel import Quantity, Unit


def _finding(confidence: float) -> Finding:
    return Finding(
        domain="physiology",
        subject_ref="movement:sprint#12",
        time_span=TimeSpan(start_ms=1200, end_ms=3400),
        claim="Primary energy contribution was the ATP-PC system.",
        quantities=[Quantity(name="pcr_depletion", value=0.62, unit=Unit.FRACTION)],
        mechanism="Sub-6s maximal effort favors phosphocreatine hydrolysis.",
        confidence=confidence,
    )


def test_finding_accepts_valid_confidence() -> None:
    assert _finding(0.81).confidence == 0.81


def test_finding_rejects_out_of_range_confidence() -> None:
    with pytest.raises(ValueError):
        _finding(1.5)
