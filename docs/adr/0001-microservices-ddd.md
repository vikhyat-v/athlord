# ADR 0001 — Microservices with Domain-Driven Design

- **Status:** Accepted
- **Date:** 2026-07-11
- **Deciders:** Principal AI Architect, Software Architect, Distributed Systems Engineer

## Context

Athlord spans ~20 disciplines with independent rates of change, heterogeneous compute profiles
(GPU-heavy CV vs. stateless APIs vs. graph queries), and a mandate for modularity and
scientific correctness. A monolith would couple these and throttle parallel work and scaling.

## Decision

Decompose the system into **microservices aligned to DDD bounded contexts** (see
`docs/architecture/02-bounded-contexts.md`). Each scientific field and platform capability is
its own service, owning its data and model, communicating via a Published Language (event and
DTO schemas in `libs/`).

## Consequences

- **+** Independent deploy/scale/test per domain; clear ownership; parallel development.
- **+** New scientific agents plug in without touching the core (Open/Closed).
- **−** Operational complexity (many services, distributed tracing, eventual consistency).
- We mitigate with strong platform tooling: shared service template, DI container, OpenTelemetry,
  contract tests, and a saga orchestrator.

## Alternatives Considered

- **Modular monolith:** simpler ops but couples GPU and stateless scaling and slows independent
  evolution of scientific domains. Rejected for scale/modularity goals.
- **Serverless-only:** poor fit for long-running GPU pipelines and stateful model loading.
