# ADR 0002 — Event-Driven, Choreographed Analysis Pipeline

- **Status:** Accepted
- **Date:** 2026-07-11
- **Deciders:** Distributed Systems Engineer, Backend Engineer, Principal AI Architect

## Context

The analysis flow is long (video → explanation), heavy, and staged, with a fan-out/fan-in step
across many agents. Stages have very different latencies and resource needs and must scale and
fail independently. We also need replay for reproducibility.

## Decision

Use an **event-driven architecture** over **RabbitMQ**. Stages are **choreographed** (each
reacts to the previous stage's event) while a lightweight **Analysis Orchestrator** owns the
**saga** state (sequencing, timeouts, retries, compensation, replay). Events use versioned,
JSON-Schema-validated envelopes with `analysis_id` correlation and `trace_id` propagation.
Delivery is at-least-once with idempotent consumers. State-change+event atomicity uses the
transactional outbox pattern.

## Consequences

- **+** Independent scaling of stages; natural fan-out to agents; resilience via DLQ + retries.
- **+** Replayability supports reproducible analyses.
- **−** Eventual consistency and debugging complexity; requires strong tracing and idempotency.

## Alternatives Considered

- **Synchronous orchestration (one service calls the next):** simpler mental model but brittle,
  couples availability, and blocks on the slowest stage.
- **Kafka:** excellent for high-throughput streaming/log replay; RabbitMQ chosen for richer
  routing and simpler ops at current scale. Revisit if event volume demands a log-based broker.
