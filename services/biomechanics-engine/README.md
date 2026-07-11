# biomechanics-engine

**Layer:** Science Engine

Deterministic biomechanical analysis of joints and gait; emits quantified findings.

**Data stores:** TimescaleDB

## Pipeline Contract

### Consumes (events)

- `MovementReconstructed`
- `PhysicsComputed`

### Emits (events)

- `BiomechanicsComputed`
- `AgentFindingsReady`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Scientific Scope

This context studies:

- Movement quality
- Joint angles
- Joint velocity
- Joint acceleration
- Stride length
- Stride frequency
- Cadence
- Ground contact time
- Hip extension
- Hip rotation
- Pelvic stability
- Knee flexion
- Ankle dorsiflexion
- Foot strike
- Running economy
- Change of direction
- Agility
- Landing
- Takeoff
- Jump height
- Movement efficiency
- Movement symmetry
- Movement variability
- Mechanical efficiency

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
