"""Unit tests for the event envelope contract."""

from uuid import uuid4

from athlord_events import EventEnvelope, EventType


def test_caused_propagates_correlation_and_sets_causation() -> None:
    analysis_id = uuid4()
    root = EventEnvelope(
        event_type=EventType.ANALYSIS_REQUESTED,
        analysis_id=analysis_id,
        trace_id="trace-abc",
    )

    child = root.caused(EventType.VIDEO_INGESTED, {"video_uri": "s3://x"})

    assert child.analysis_id == analysis_id
    assert child.trace_id == "trace-abc"
    assert child.causation_id == root.event_id
    assert child.event_type is EventType.VIDEO_INGESTED
    assert child.payload["video_uri"] == "s3://x"


def test_envelope_is_immutable() -> None:
    env = EventEnvelope(event_type=EventType.VIDEO_INGESTED, analysis_id=uuid4())
    try:
        env.schema_version = "2.0"  # type: ignore[misc]
    except Exception:  # pydantic raises on frozen mutation
        return
    raise AssertionError("Envelope should be immutable")
