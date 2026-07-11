# 03 — Processing Pipeline & Event Catalog

The core value flow is an asynchronous, event-driven pipeline that transforms raw input into a
cited scientific explanation. This document defines the stages, the events between them, and the
saga that governs the whole run.

## 1. Pipeline Stages

```
Video ─► Frame Extraction ─► Object Detection ─► Pose Estimation ─► Tracking
      ─► Movement Reconstruction ─► Physics Engine ─► Biomechanics Engine
      ─► Scientific Agent Army ─► Knowledge Graph ─► Reasoning Engine
      ─► Prediction Engine ─► Master Intelligence Agent
      ─► Scientific Report Generator ─► Dashboard
```

Wearable/context inputs (HR, GPS, IMU, EMG, force plates, weather, load history) join at the
Science Engines and Agent stages, time-aligned to the Movement Timeline.

## 2. Event Catalog (Published Language)

Events live in `libs/athlord-events`. Every event carries an envelope:

```jsonc
{
  "event_id": "uuid",
  "event_type": "PosesEstimated",
  "schema_version": "1.0",
  "occurred_at": "RFC3339",
  "analysis_id": "uuid",          // correlation id across the whole run
  "causation_id": "uuid",         // the event that caused this one
  "trace_id": "otel-trace-id",
  "payload": { /* type-specific */ }
}
```

| # | Event | Emitted by | Consumed by | Payload (essentials) |
| - | ----- | ---------- | ----------- | -------------------- |
| 1 | `AnalysisRequested` | api-gateway | orchestrator | source refs, athlete/match ids, options |
| 2 | `VideoIngested` | media | orchestrator | video uri, codec, fps, duration |
| 3 | `FramesExtracted` | media | cv-detection | frame manifest uri, sampling policy |
| 4 | `ObjectsDetected` | cv-detection | cv-pose, cv-tracking | detections per frame (bbox, class, conf) |
| 5 | `PosesEstimated` | cv-pose | cv-tracking, movement-reconstruction | keypoints 2D/3D per subject |
| 6 | `TracksResolved` | cv-tracking | movement-reconstruction | stable track ids, associations |
| 7 | `GeometryResolved` | cv-geometry | movement-reconstruction | calibration, depth, field coords |
| 8 | `MovementReconstructed` | movement-reconstruction | physics-engine, biomechanics-engine, agents | **Movement Timeline** (world-space kinematics) |
| 9 | `PhysicsComputed` | physics-engine | biomechanics-engine, agents, reasoning | forces, momenta, energy, GRF, COM |
| 10 | `BiomechanicsComputed` | biomechanics-engine | agents, reasoning | joint kinematics, stride, symmetry |
| 11 | `AgentFindingsReady` | each agent | master-agent, reasoning, kg | `Finding[]` (see agent-army doc) |
| 12 | `KnowledgeLinked` | knowledge-graph | reasoning, master-agent | graph node/edge references for findings |
| 13 | `EvidenceRetrieved` | rag-evidence | reasoning, master-agent | citations per claim |
| 14 | `CausalChainInferred` | reasoning-engine | master-agent | causal DAG over findings |
| 15 | `PredictionsReady` | prediction-engine | master-agent | fatigue/injury/performance/next-action |
| 16 | `ExplanationComposed` | master-agent | report-generator | fused causal explanation (WHY/HOW/…) |
| 17 | `ReportGenerated` | report-generator | api-gateway/notifications | report doc + visualization payloads |
| 18 | `AnalysisCompleted` / `AnalysisFailed` | orchestrator | api-gateway, notifications | final status |

## 3. Fan-out / Fan-in

The Agent Army is a **fan-out/fan-in** step. `MovementReconstructed` + `PhysicsComputed` +
`BiomechanicsComputed` fan out to all registered agents in parallel. The orchestrator tracks
which agents are expected (from the agent registry) and waits for all `AgentFindingsReady`
events (or per-agent timeouts) before triggering the Master Agent. This is scale-out friendly:
adding an agent adds a consumer, not a code change elsewhere.

## 4. Saga & Reliability

The **Analysis Orchestrator** runs a saga per `analysis_id`:

- Persists stage state (`PENDING → RUNNING → DONE/FAILED`) in PostgreSQL.
- Enforces per-stage timeouts and bounded retries with exponential backoff.
- On unrecoverable failure, emits `AnalysisFailed` and runs compensations (e.g., mark partial
  artifacts, release GPU reservations).
- Supports **replay**: re-emitting a stage's input event re-runs from that point (idempotent
  consumers make this safe).

Idempotency: consumers key on `(analysis_id, stage, input_event_id)` and store results
idempotently; duplicate deliveries are no-ops.

## 5. Sequence (happy path)

See [`../diagrams/pipeline-sequence.mmd`](../diagrams/pipeline-sequence.mmd) for the rendered
sequence diagram. Textual summary:

1. Client uploads video → gateway creates analysis → `AnalysisRequested`.
2. Media transcodes + extracts frames → `VideoIngested`, `FramesExtracted`.
3. CV chain: detect → pose → track → geometry → `MovementReconstructed`.
4. Science engines compute physics & biomechanics.
5. Agents fan out, each emits `Finding[]`.
6. KG links findings; RAG retrieves evidence.
7. Reasoning infers causal chain; Prediction forecasts.
8. Master Agent composes the explanation.
9. Report Generator renders; gateway notifies client (WebSocket) → Dashboard.

## 6. Real-Time Updates

The Dashboard subscribes over WebSockets (via the gateway). The orchestrator publishes progress
events (`stage.started`, `stage.completed`) to a Redis pub/sub channel keyed by `analysis_id`;
the gateway relays them to subscribed clients for live progress and partial results.

## 7. Latency & Throughput Notes

- Stages are independently scalable; GPU-bound stages (detection, pose) get dedicated worker
  pools sized by queue depth.
- Frame sampling policy is adaptive: dense sampling around detected key events, sparse elsewhere.
- The pipeline supports both **batch** (post-match) and **near-real-time** (training) profiles
  selected via `AnalysisRequested.options.profile`.
