# athlord-contracts

Published Language for Athlord's REST/synchronous surface and the structured `Finding` that
every scientific agent emits.

- `Finding`, `TimeSpan`, `CausalLink`, `Evidence` — the machine-usable reasoning atoms.
- `AnalysisRequest`, `AnalysisStatus`, `Explanation` — API DTOs for starting runs and returning
  the Master Agent's five-part explanation.

These Pydantic models are the source for OpenAPI schemas and the frontend's generated TypeScript
types, keeping backend and frontend contracts in lockstep. See ADR 0004 and
[`../../docs/architecture/04-agent-army.md`](../../docs/architecture/04-agent-army.md).
