# athlord-science-kernel

Shared scientific primitives so every engine and agent speaks one measurement language:

- `Unit` — SI-anchored unit catalog (kinematics, kinetics, physiology, dimensionless).
- `Quantity` — a named value with unit and optional 95% confidence interval (validated).
- `Vector3` — immutable 3D vector for world-space positions/velocities/forces.

Findings are *quantified*, not asserted; `Quantity` is the atom that lets the Reasoning Engine
propagate uncertainty along causal edges.
