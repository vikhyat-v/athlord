# 08 — Database Design (Phase 3)

> Phase 3 deliverable. Builds on the polyglot model in [`05-data-architecture.md`](05-data-architecture.md).

This document specifies the concrete schemas, ownership, and migration strategy for Athlord's
data-owning services. Every schema here is implemented as SQLAlchemy 2.0 models + Alembic
migrations and has been verified by applying (and reverting) the migrations against real
PostgreSQL 16 and TimescaleDB (pg16) instances.

## 1. Principles

1. **Schema-per-context.** Each bounded context owns a dedicated PostgreSQL schema and its own
   Alembic history (a per-service `alembic_version_<service>` table). No service reads another's
   tables; cross-context references are stored as plain **indexed UUIDs**, not foreign keys.
2. **Shared code, not shared schema.** The `libs/athlord-persistence` toolkit supplies the
   declarative-base factory, constraint naming convention, timestamp/UUID mixins, the
   outbox/inbox mixins, and the Alembic run helper — so all schemas look and migrate identically
   without coupling their data.
3. **Deterministic constraints.** One `NAMING_CONVENTION` names every PK/FK/UQ/IX/CK across all
   services, keeping migrations diffable and downgrades reliable.
4. **Reproducibility.** Analyses pin dataset/model/config/code versions (`analyses.version_refs`,
   `config_hash`); time-series and corpus are append-friendly and versioned.

## 2. Store Ownership Map

| Store | Service | Schema(s) | Contents |
| ----- | ------- | --------- | -------- |
| PostgreSQL | `identity` | `identity` | Organizations, users, RBAC (roles/permissions), refresh tokens. |
| PostgreSQL | `registry` | `registry`, `medical` | Teams, athletes, profiles, matches, clips; segregated medical records & injuries. |
| PostgreSQL | `orchestrator` | `orchestrator` | Analyses, per-stage saga state, findings, reports, **outbox**, **inbox**. |
| PostgreSQL | `rag-evidence` | `rag` | Scientific corpus catalog (documents, chunks) — the citation system of record. |
| TimescaleDB | `sensor-ingest` | `sensor` | Sensor series catalog + `sensor_sample` hypertable + 1 s continuous aggregate. |
| TimescaleDB | `physics-engine` | `physics` | `com_kinematics` + `grf_sample` hypertables + 100 ms aggregate. |
| TimescaleDB | `biomechanics-engine` | `biomechanics` | `joint_kinematics` hypertable + 100 ms aggregate. |
| Qdrant | `rag-evidence` | `evidence_chunks` collection | Chunk embeddings + filterable payload indexes. |
| Neo4j | `knowledge-graph` | — | Scientific graph (**Phase 4**). |

## 3. Operational Schemas (PostgreSQL)

### 3.1 `identity`
RBAC model. `organizations 1—* users`; `users *—* roles *—* permissions` via
`user_roles` / `role_permissions`; `refresh_tokens *—1 users` (only a SHA-256 **hash** is
stored; rotation revokes the prior token). Emails are globally unique; users are indexed by
organization.

### 3.2 `registry` + `medical`
Operational: `teams 1—* athletes 1—* athlete_profiles` (profiles are **time-dated history**, not
mutated, so analyses reproduce against the profile current at analysis time); `teams 1—* matches
1—* clips`; a clip may also point directly at a focal athlete. `organization_id` on `teams` is a
logical reference to the identity context (indexed UUID, no FK).

Health data lives in a **separate `medical` schema** with stricter access control:
`medical_records` and `injuries`. These carry cross-schema FKs to `registry.athletes` so records
cascade with the athlete while remaining physically and permission-wise segregated. Clinical
payloads are application-layer encrypted before storage.

### 3.3 `orchestrator`
The saga coordinator. `analyses` holds one row per run with reproducibility metadata and lifecycle
`status`. `analysis_stages` holds per-stage state with a `UNIQUE(analysis_id, stage)` guard for
idempotent transitions; stage names come from the `PipelineStage` enum, which mirrors
[`03-pipeline.md`](03-pipeline.md). `findings` stores the full `athlord_contracts.Finding` payload
as JSONB plus promoted, indexed columns (`domain`, `confidence`, time span) for fast filtering.
`reports` points at generated artifacts in object storage. `outbox` and `inbox` implement
ADR 0006 (a partial index on `outbox(occurred_at) WHERE published_at IS NULL` drives the relay).

### 3.4 `rag`
The corpus catalog and citation system of record. `documents` is deduplicated by
`UNIQUE(source, external_id)` (idempotent ingestion) and indexed by `doi`, `year`, `discipline`,
`quality_tier`. `chunks 1—* documents`, each carrying a unique `qdrant_point_id` that links it to
its embedding in Qdrant, so every retrieval resolves back to a citable, versioned document.

## 4. Time-Series Schemas (TimescaleDB)

All high-rate signals are **hypertables** partitioned on a `ts` timestamp. Because TimescaleDB
requires the partition column in every unique index, the primary keys are composite and always
include `ts`.

| Table | Key | Chunk | Rollup | Compression |
| ----- | --- | ----- | ------ | ----------- |
| `sensor.sensor_sample` | `(series_id, ts)` | 7 days | `sensor_sample_1s` (1 s avg/min/max) | segment by `series_id`, after 7 days |
| `physics.com_kinematics` | `(analysis_id, track_ref, ts)` | 1 day | `com_kinematics_100ms` (speed/height) | segment by `analysis_id, track_ref`, after 3 days |
| `physics.grf_sample` | `(analysis_id, track_ref, ts)` | 1 day | — | — |
| `biomechanics.joint_kinematics` | `(analysis_id, track_ref, joint, ts)` | 1 day | `joint_kinematics_100ms` (angle/vel/moment) | segment by `analysis_id, track_ref, joint`, after 3 days |

Scalar channels use `value`; vector channels (accelerometer, gyroscope, GPS velocity) use
`x`/`y`/`z`. Continuous aggregates back the dashboard graphs and are refreshed by a policy;
because a continuous aggregate cannot be created inside a transaction, that DDL runs in an Alembic
`autocommit_block`.

## 5. Vector Store (Qdrant)

The `evidence_chunks` collection stores chunk embeddings (default 1024-d, cosine). Payload indexes
on `document_id`, `discipline`, `quality_tier`, `doi`, `source`, and `year` enable hybrid
retrieval (vector similarity + metadata filter + optional graph-guided expansion). Bootstrap is
idempotent (`ensure_collection`) and safe to run on every start-up.

## 6. Migrations

- Each service has `alembic.ini`, `migrations/env.py` (a thin wrapper over
  `athlord_persistence.alembic_support.run_migrations`), and `migrations/versions/`.
- `env.py` resolves the connection URL from environment variables and creates the owned schema
  before running; migrations additionally `CREATE SCHEMA IF NOT EXISTS` (and, for time-series,
  `CREATE EXTENSION IF NOT EXISTS timescaledb`).
- Downgrades drop tables but **retain the schema and extension**, since the Alembic version table
  lives in the service schema.
- Run for a service: `cd services/<svc> && alembic upgrade head` (env vars supply the DSN).

## 7. Verification

The following were exercised end-to-end during Phase 3:

- `identity`, `registry`, `orchestrator`, `rag` migrations applied + reverted + re-applied on
  PostgreSQL 16 — tables, composite/association keys, cross-schema FKs, partial outbox index, and
  per-service version tables all confirmed.
- `sensor`, `physics`, `biomechanics` migrations on TimescaleDB — 4 hypertables, 3 continuous
  aggregates, and 3 compression policies created and cleanly torn down.
- Qdrant `ensure_collection` — idempotent creation with the correct vector geometry and all six
  payload indexes.
