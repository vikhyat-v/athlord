# agent-physiology

**Layer:** Agent Army

Physiological interpretation of effort, energy systems, fatigue, and recovery.

**Data stores:** Neo4j (read), Qdrant (read)

## Pipeline Contract

### Consumes (events)

- `MovementReconstructed`
- `PhysicsComputed`
- `BiomechanicsComputed`

### Emits (events)

- `AgentFindingsReady`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Scientific Scope

This context studies:

- Heart rate
- HRV
- VO2 max
- Oxygen consumption
- Respiration
- Cardiac output
- Blood flow
- ATP
- ATP-PC
- Aerobic system
- Anaerobic system
- Lactate
- Recovery
- Sleep
- Hydration
- Nutrition
- Hormones
- Fatigue
- Muscle fiber recruitment
- Energy systems
- Homeostasis

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
