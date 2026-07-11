# orchestrator

**Layer:** Platform

Saga owner for each analysis: stage sequencing, timeouts, retries, compensation, and replay across the event-driven pipeline.

**Data stores:** PostgreSQL, Redis

## Pipeline Contract

### Consumes (events)

- `AnalysisRequested`
- `VideoIngested`
- `FramesExtracted`
- `MovementReconstructed`
- `PhysicsComputed`
- `BiomechanicsComputed`
- `AgentFindingsReady`
- `CausalChainInferred`
- `PredictionsReady`
- `ExplanationComposed`
- `ReportGenerated`

### Emits (events)

- `AnalysisCompleted`
- `AnalysisFailed`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
