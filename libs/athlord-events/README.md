# athlord-events

Published Language for Athlord's event-driven pipeline. Provides the immutable
`EventEnvelope` and the `EventType` catalog shared by every producer and consumer.

- Envelope carries `analysis_id` (correlation), `causation_id` (causal chain), and `trace_id`
  (OpenTelemetry) so a run is traceable end-to-end.
- Use `envelope.caused(next_type, payload)` to emit the next pipeline event while preserving
  correlation and causation.

See the full event catalog in [`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

```python
from athlord_events import EventEnvelope, EventType

root = EventEnvelope(event_type=EventType.ANALYSIS_REQUESTED, analysis_id=analysis_id)
next_event = root.caused(EventType.VIDEO_INGESTED, {"video_uri": "s3://..."})
```
