# ADR 0005 — LangGraph-Based Master Reasoning Agent

- **Status:** Accepted
- **Date:** 2026-07-11
- **Deciders:** Principal AI Architect, Staff ML Engineer, Neuroscientist (domain advisor)

## Context

The Master Scientific Reasoning Agent must fuse many agents' findings into a causal explanation,
never merely summarize, resolve conflicts, attach citations, and answer WHY/HOW/CAUSE/NEXT/CHANGE
with guardrails against uncited strong claims. This is a multi-step, stateful, inspectable
workflow — not a single prompt.

## Decision

Implement the Master Agent as a **LangGraph** state machine over a typed reasoning state, with
explicit nodes: validate/normalize findings → resolve conflicts → build causal DAG → attach
evidence → compose five-part explanation → self-critique. Model providers sit behind a port so
Athlord is not locked to one LLM vendor. CrewAI/AutoGen back multi-agent deliberation for
cross-domain debate where it measurably improves inference.

## Consequences

- **+** Inspectable, testable, resumable reasoning; per-node guardrails; provider-agnostic.
- **+** Deterministic structure around non-deterministic LLM steps improves reliability & audit.
- **−** More moving parts than a single call; requires state schema versioning and eval harness.

## Alternatives Considered

- **Single large prompt with all findings:** brittle, hard to guardrail, no conflict handling,
  poor traceability. Rejected.
- **Pure rule engine:** transparent but can't handle open-ended cross-domain causal narrative.
  Used *within* nodes (e.g., conflict rules) rather than as the whole agent.
