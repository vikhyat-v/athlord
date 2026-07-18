# 07 — Folder Structure (Phase 2)

Athlord is a polyglot monorepo. This document is the map; the directories described here are
scaffolded in the repo with per-module READMEs and build files.

## 1. Top-Level Layout

```
athlord/
├── README.md
├── Makefile                    # developer entrypoints (up, test, lint, fmt, scaffold)
├── docker-compose.yml          # local dev: all data stores + core services
├── .env.example                # documented environment variables
├── .gitignore
├── CONTRIBUTING.md
├── pyproject.toml              # workspace-wide tooling config (ruff, black, mypy, pytest)
│
├── docs/                       # Phase 1 architecture, ADRs, diagrams, glossary
│   ├── architecture/
│   ├── adr/
│   └── diagrams/
│
├── libs/                       # shared Python packages (installed editable across services)
│   ├── athlord-contracts/      # API DTOs (Pydantic) — Published Language for REST
│   ├── athlord-events/         # event envelopes + schemas — Published Language for EDA
│   ├── athlord-observability/  # logging, tracing, metrics helpers
│   ├── athlord-persistence/    # SQLAlchemy base factory, mixins, sessions, outbox/inbox, Alembic
│   └── athlord-science-kernel/ # shared scientific value objects & units (SI, quantities)
│
├── services/                   # one microservice per bounded context (Clean Architecture)
│   ├── _template/              # reference service; copy to start a new one
│   ├── api-gateway/
│   ├── identity/
│   ├── registry/
│   ├── media/
│   ├── sensor-ingest/
│   ├── orchestrator/
│   ├── notifications/
│   ├── cv-detection/
│   ├── cv-pose/
│   ├── cv-tracking/
│   ├── cv-geometry/
│   ├── movement-reconstruction/
│   ├── physics-engine/
│   ├── biomechanics-engine/
│   ├── agent-physiology/
│   ├── agent-chemistry/
│   ├── agent-anatomy/
│   ├── agent-neuroscience/
│   ├── agent-psychology/
│   ├── agent-tactical/
│   ├── agent-sports-medicine/
│   ├── agent-environment/
│   ├── knowledge-graph/
│   ├── rag-evidence/
│   ├── reasoning-engine/
│   ├── prediction-engine/
│   ├── master-agent/
│   └── report-generator/
│
├── frontend/                   # Next.js + React + TypeScript dashboard
│   ├── app/                    # routes (coach, athlete, medical dashboards)
│   ├── components/             # UI + visualization components
│   ├── lib/                    # API client, generated types, hooks
│   └── package.json
│
├── infra/                      # infrastructure as code & ops
│   ├── docker/                 # shared Dockerfiles / base images
│   ├── k8s/                    # Helm charts / manifests (cpu & gpu pools)
│   ├── ci/                     # CI/CD pipeline definitions
│   └── observability/          # OTel/Prometheus/Grafana/Loki config
│
├── data/                       # sample fixtures, seed data, model registry pointers
│   ├── samples/
│   └── seeds/
│
└── scripts/                    # developer tooling (scaffolding, codegen, checks)
```

## 2. Per-Service Layout (Clean Architecture)

Every service under `services/` follows the same skeleton (mirrors
[`01-principles.md`](01-principles.md)):

```
services/<name>/
├── README.md                   # scope, responsibilities, events in/out, APIs
├── pyproject.toml              # deps + tooling for this service
├── Dockerfile
├── alembic.ini                 # (data-owning services) migration config
├── migrations/                 # (data-owning services) Alembic env + versioned migrations
│   ├── env.py                  # thin wrapper over athlord_persistence.run_migrations
│   └── versions/
├── src/<pkg>/
│   ├── __init__.py
│   ├── main.py                 # composition root (DI wiring, app/consumer bootstrap)
│   ├── domain/                 # pure entities, value objects, domain services
│   ├── application/            # use cases + ports (interfaces) + DTOs
│   ├── adapters/
│   │   ├── inbound/            # api routers / event consumers
│   │   └── outbound/           # repositories / external clients
│   └── infrastructure/         # config, DI container
│       ├── db/                 # (relational) declarative base + SQLAlchemy models
│       └── vector/             # (rag-evidence) Qdrant collection bootstrap
└── tests/
    ├── unit/
    └── integration/
```

Concrete schemas, per-service Alembic migrations, and store selection are specified in
[`08-database-design.md`](08-database-design.md) (Phase 3).

The `_template` service is a working reference implementation of this skeleton. New services are
created by `make scaffold NAME=<name>` (see `scripts/scaffold_service.py`), which copies the
template and rewrites package names.

## 3. Shared Libraries

- **`athlord-contracts`** — Pydantic models for REST DTOs; the single source for OpenAPI and the
  frontend's generated TypeScript types.
- **`athlord-events`** — the event envelope, the event-type registry, and JSON Schemas. Every
  producer/consumer imports from here so contracts never drift.
- **`athlord-observability`** — structured logging, OpenTelemetry setup, and metric helpers so all
  services emit consistent telemetry and propagate `analysis_id`/`trace_id`.
- **`athlord-science-kernel`** — SI units, `Quantity` value objects, coordinate frames, and shared
  scientific primitives used by the engines and agents.
- **`athlord-persistence`** — SQLAlchemy 2.0 base factory (schema-per-service isolation), naming
  convention, timestamp/UUID mixins, session/unit-of-work helper, transactional outbox + inbox
  mixins, and the Alembic run helper. Shares *code*, never a schema.

## 4. Conventions

- Python package names use underscores (`athlord_contracts`), directories use hyphens
  (`athlord-contracts`).
- Each service owns its migrations; no shared DB schema.
- Tests live beside their service; the root `Makefile` runs them per-service or all at once.
- No service imports another service's `src/`; they share only via `libs/`.
