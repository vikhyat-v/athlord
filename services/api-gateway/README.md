# api-gateway

**Layer:** Platform

Edge for the dashboard: authentication/authorization, routing, rate limiting, WebSocket fan-out, and a backend-for-frontend aggregation layer.

**Data stores:** Redis

## Pipeline Contract

### Consumes (events)

- `ReportGenerated`
- `AnalysisCompleted`
- `AnalysisFailed`

### Emits (events)

- `AnalysisRequested`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
