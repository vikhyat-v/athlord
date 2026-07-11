# cv-geometry

**Layer:** Perception

Camera calibration, depth estimation, field coordinates, multi-camera fusion.

## Pipeline Contract

### Consumes (events)

- `FramesExtracted`
- `ObjectsDetected`

### Emits (events)

- `GeometryResolved`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Scientific Scope

This context studies:

- Camera calibration
- Depth estimation
- Field coordinates
- Multi-camera fusion

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
