# cv-pose

**Layer:** Perception

2D/3D pose, skeleton, and joint extraction (MediaPipe, MMPose, OpenPose).

## Pipeline Contract

### Consumes (events)

- `ObjectsDetected`

### Emits (events)

- `PosesEstimated`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Scientific Scope

This context studies:

- Pose estimation
- 3D pose
- Skeleton extraction
- Joint detection

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
