# ADR 0006 — Transactional Outbox & Idempotent Inbox

- **Status:** Accepted
- **Date:** 2026-07-11
- **Deciders:** Distributed Systems Engineer, Backend Engineer, Database Architect

## Context

Athlord's pipeline is event-driven (ADR 0002): a stage changes its own state in PostgreSQL and
then emits an event to RabbitMQ that triggers the next stage. Doing these as two independent
operations is unsafe — a crash between the database commit and the broker publish either loses
the event (state advanced, nothing downstream fires) or, if ordered the other way, publishes an
event for a change that later rolls back. "Dual-write" has no atomic guarantee across two
systems. We also need consumers to tolerate the broker's at-least-once delivery without
double-processing (e.g. running a stage twice).

## Decision

Adopt the **transactional outbox** for producing events and an **idempotent inbox** for
consuming them.

- **Outbox:** every state-changing use case writes its domain rows *and* an `outbox` row in the
  **same** database transaction. A separate relay polls unpublished rows (via a partial index on
  `published_at IS NULL`), publishes them to RabbitMQ, and marks them published. Because the
  domain change and the outbox insert commit atomically, an event exists **iff** its state change
  committed.
- **Inbox:** consumers record each handled message's id in an `inbox` table keyed by
  `(message_id, consumer)`. A duplicate delivery collides on the primary key and is skipped, so
  handlers are effectively exactly-once even over at-least-once transport.

Both are provided as reusable mixins in `libs/athlord-persistence` (`OutboxEntryMixin`,
`InboxEntryMixin`) so every relational service implements the pattern identically in its own
schema. The orchestrator is the first adopter (`orchestrator.outbox` / `orchestrator.inbox`).

## Consequences

- **+** No lost or phantom events; end-to-end reliability without distributed transactions/2PC.
- **+** Natural replay and audit — the outbox is a durable log of everything emitted.
- **+** Idempotent consumers make retries and redelivery safe.
- **−** Adds a relay process and polling latency (bounded, tunable); outbox/inbox tables need a
  retention/cleanup policy.
- **−** Event ordering is per-aggregate, not global; consumers must not assume total order.

## Alternatives Considered

- **Direct dual-write (publish then/So commit):** simplest, but no atomicity — rejected.
- **Two-phase commit (XA) across DB and broker:** strong guarantee but poor performance,
  operational fragility, and weak broker support — rejected.
- **Change Data Capture (Debezium on the WAL):** removes the relay poll but adds Kafka/Connect
  infrastructure. Deferred; the outbox table shape is CDC-compatible if we adopt it later.
