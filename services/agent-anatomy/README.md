# agent-anatomy

**Layer:** Agent Army

Musculoskeletal structures, chains, and loading engaged by the movement.

**Data stores:** Neo4j (read), Qdrant (read)

## Pipeline Contract

### Consumes (events)

- `MovementReconstructed`
- `BiomechanicsComputed`

### Emits (events)

- `AgentFindingsReady`

Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).

## Scientific Scope

This context studies:

- Bones
- Muscles
- Ligaments
- Tendons
- Cartilage
- Fascia
- Joints
- Muscle chains
- Origin
- Insertion
- Muscle recruitment
- Movement chains
- Joint loading
- Connective tissue

## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
