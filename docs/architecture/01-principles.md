# 01 — Architecture Principles

This document defines the engineering doctrine every Athlord service must follow. It exists so
that ~20 disciplines and any number of contributors converge on one coherent system.

## 1. Domain-Driven Design (DDD)

Athlord's complexity is *domain* complexity (science), so the domain leads the design.

- **Ubiquitous language.** Terms are defined once in [`../glossary.md`](../glossary.md) and used
  identically in code, events, APIs, and docs (e.g., *Movement Timeline*, *Kinematic Frame*,
  *Reasoning Chain*, *Finding*, *Explanation*).
- **Bounded contexts.** Each scientific field and platform capability is its own bounded context
  with an explicit boundary and its own model. A "muscle" in Anatomy is not the same object as a
  "muscle" reference in Physiology; contexts translate at their edges.
- **Context mapping.** Relationships between contexts are explicit (Customer/Supplier,
  Conformist, Anti-Corruption Layer). The pipeline is a *Published Language*: the event schemas
  in `libs/athlord-events`. See [`02-bounded-contexts.md`](02-bounded-contexts.md).
- **Aggregates & invariants.** Each context guards its own invariants (e.g., a *Match* aggregate
  owns its *Clips*; a *KinematicFrame* is immutable once emitted).

## 2. Clean Architecture (Hexagonal / Ports & Adapters)

Every service is layered so that business logic never depends on frameworks, databases, or
transport. Dependencies point **inward**.

```
        ┌───────────────────────────────────────────────┐
        │                 Frameworks / I/O               │  (FastAPI, SQLAlchemy,
        │  ┌─────────────────────────────────────────┐   │   Neo4j driver, Celery,
        │  │            Interface Adapters            │   │   Qdrant, OpenCV ...)
        │  │  ┌───────────────────────────────────┐   │   │
        │  │  │           Application             │   │   │  (use cases, orchestration)
        │  │  │   ┌───────────────────────────┐   │   │   │
        │  │  │   │          Domain           │   │   │   │  (entities, value objects,
        │  │  │   │  (pure, no dependencies)  │   │   │   │   domain services, policies)
        │  │  │   └───────────────────────────┘   │   │   │
        │  │  └───────────────────────────────────┘   │   │
        │  └─────────────────────────────────────────┘   │
        └───────────────────────────────────────────────┘
```

Standard per-service package layout:

```
service/
└── src/<service_name>/
    ├── domain/          # entities, value objects, domain services, domain events
    ├── application/     # use cases, ports (interfaces), DTOs
    ├── adapters/        # inbound (api, consumers) + outbound (repos, clients)
    ├── infrastructure/  # framework wiring, DI container, config, migrations
    └── main.py          # composition root
```

- The **domain** layer is pure Python — no imports of FastAPI, ORMs, or drivers.
- The **application** layer defines **ports** (abstract interfaces) it needs.
- The **adapters** layer implements those ports against concrete tech.
- The **composition root** (`main.py` / DI container) wires implementations to ports.

## 3. Event-Driven Architecture (EDA)

The analysis pipeline is asynchronous and choreographed via domain events on RabbitMQ.

- **Events are facts** in the past tense: `VideoIngested`, `FramesExtracted`, `PosesEstimated`,
  `MovementReconstructed`, `PhysicsComputed`, `AgentFindingsReady`, `ExplanationComposed`.
- **Choreography over orchestration** for the pipeline stages (each stage reacts to the
  previous), with a lightweight **Analysis Orchestrator** tracking saga state and handling
  timeouts, retries, and compensation.
- **At-least-once delivery** with **idempotent consumers** keyed by `(analysis_id, stage)`.
- **Schema-versioned contracts** (Published Language) with backward compatibility rules.
- **Dead-letter queues** and **replay** for resilience and reproducibility.

Details and the full event catalog: [`03-pipeline.md`](03-pipeline.md).

## 4. SOLID

| Principle | Applied as |
| --------- | ---------- |
| **S**ingle Responsibility | One reason to change per class/module; agents do one science. |
| **O**pen/Closed | New agents/sports/data-sources added via plugins & registries, not edits to core. |
| **L**iskov Substitution | All agents implement a common `ScientificAgent` port and are interchangeable to the Master Agent. |
| **I**nterface Segregation | Narrow ports (e.g., `FrameReader`, `PoseEstimator`, `EvidenceRetriever`) rather than fat services. |
| **D**ependency Inversion | High-level policy depends on abstractions; concrete adapters are injected. |

## 5. Dependency Injection

- Constructor injection everywhere; no global singletons in domain/application code.
- A per-service DI container in `infrastructure/` composes the object graph at startup.
- Tests inject fakes/stubs for ports, enabling fast, deterministic unit tests with no I/O.

## 6. Asynchronous & Concurrent Processing

- CPU/GPU-bound work (decode, detection, pose, tracking, ML agents) runs as **Celery tasks** on
  dedicated workers; the API layer stays responsive.
- I/O-bound services use `asyncio` (FastAPI, async DB drivers, async message consumers).
- Backpressure via bounded queues and concurrency limits per worker pool.

## 7. Scalability & Statelessness

- API and reasoning services are **stateless** and horizontally scalable behind the gateway.
- State lives in the data stores and the object store, never in service memory.
- GPU worker pools scale independently from stateless pools (see deployment diagram).

## 8. Cross-Cutting Concerns

- **Observability:** OpenTelemetry traces propagate `analysis_id` across the whole pipeline;
  structured JSON logs; Prometheus metrics; Grafana dashboards.
- **Configuration:** 12-factor. Config via environment; secrets via a secret manager; no secrets
  in code or images.
- **Security:** OAuth2/OIDC + JWT at the gateway; per-service authz; least-privilege data access;
  PII and medical data segregated and encrypted at rest.
- **Reproducibility:** every analysis records dataset version, model versions, and config hash so
  it can be re-run to the same result.
- **Testing:** unit (domain/application), integration (adapters + real stores via containers),
  contract tests (event schemas), and benchmarks for CV/ML stages.

## 9. Coding Standards

- Python: `ruff` + `black` + `mypy --strict`; docstrings on every module, class, and function.
- TypeScript: `eslint` + `prettier`; strict TS config.
- No placeholders, no `TODO` markers, no fake implementations in merged code.
- Conventional Commits; trunk-based development with short-lived feature branches.

These principles are binding; deviations require an ADR in [`../adr/`](../adr/).
