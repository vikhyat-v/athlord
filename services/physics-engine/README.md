# physics-engine

**Layer:** Science Engine

Deterministic Newtonian analysis of the movement timeline; emits quantified findings.

**Data stores:** TimescaleDB

## Pipeline Contract

### Consumes (events)

- `MovementReconstructed`

### Emits (events)

- `PhysicsComputed`
- `AgentFindingsReady`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Scientific Scope

This context studies:

- Velocity
- Acceleration
- Deceleration
- Momentum
- Impulse
- Force
- Torque
- Angular momentum
- Rotational motion
- Projectile motion
- Energy transfer
- Mechanical work
- Power
- Center of mass
- Ground reaction force
- Friction
- Elasticity
- Collision
- Impact forces
- Stability
- Balance
- Equilibrium
- Inertia
- Newtonian mechanics
- Rigid body dynamics

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
