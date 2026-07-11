# ADR 0004 — Uniform `ScientificAgent` Port & `Finding` Contract

- **Status:** Accepted
- **Date:** 2026-07-11
- **Deciders:** Staff ML Engineer, Principal AI Architect, Data Scientist

## Context

The mission requires many scientific agents that must fuse into one causal explanation, and it
must be trivial to add new agents. If each agent had a bespoke interface and output shape, the
Master Agent and orchestrator would need per-agent code, violating Open/Closed and coupling the
core to every discipline.

## Decision

Define a single **`ScientificAgent`** port implemented by every agent (analytical, ML, or
LLM-assisted) and a single **`Finding`** output contract that is quantified (with uncertainty),
mechanistic, causally linked, and evidence-cited (KG + RAG). See
`docs/architecture/04-agent-army.md`. Agents register capabilities in an **agent registry**; the
orchestrator fans out to all registered agents and the Master Agent consumes generic `Finding`s.

## Consequences

- **+** New agents deploy without changes to orchestrator or Master Agent (OCP, LSP).
- **+** Downstream reasoning is machine-usable, not prose; enables causal inference and audit.
- **−** Constrains agents to a common schema; some domain nuance must fit `quantities`/`mechanism`
  fields. Mitigated by an extensible payload while keeping core fields stable.

## Alternatives Considered

- **Free-text agent outputs fused by an LLM:** flexible but unauditable, non-reproducible, and
  hard to cite/verify. Rejected for scientific rigor.
