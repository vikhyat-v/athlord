# movement-reconstruction

**Layer:** Perception

Anti-corruption layer that fuses detections, poses, tracks, and geometry into the canonical world-space Movement Timeline consumed by all science layers.

**Data stores:** Object Storage, TimescaleDB

## Pipeline Contract

### Consumes (events)

- `PosesEstimated`
- `TracksResolved`
- `GeometryResolved`

### Emits (events)

- `MovementReconstructed`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Scientific Scope

This context studies:

- Movement reconstruction
- Action recognition
- Event recognition
- Structured movement timeline

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
