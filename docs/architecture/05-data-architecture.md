# 05 — Data Architecture

Athlord uses **polyglot persistence**: each store is matched to the shape and access pattern of
its data. Services own their data; no service reaches into another's store.

## 1. Stores & Ownership

| Store | Owner service(s) | Data | Why this store |
| ----- | ---------------- | ---- | -------------- |
| **PostgreSQL** | identity, registry, orchestrator | Orgs, teams, athletes, matches, users, roles, analysis/saga state. | Strong consistency, relational integrity, transactions. |
| **TimescaleDB** | sensor-ingest, physics/biomechanics | Sensor streams; per-frame kinematics; physiology/force curves. | Hypertables, time-window queries, continuous aggregates. |
| **Neo4j** | knowledge-graph | Scientific graph: athletes↔movements↔muscles↔bones↔joints↔injuries↔papers↔tactics. | Native graph traversal for multi-hop causal queries. |
| **Qdrant** | rag-evidence | Embeddings of papers, textbooks, prior analyses; filterable metadata. | Fast ANN vector search with payload filtering. |
| **Redis** | api-gateway, orchestrator, notifications | Cache, rate limits, ephemeral job/progress state, pub/sub for WS. | In-memory speed, pub/sub, TTLs. |
| **Object Storage (S3/MinIO)** | media, report-generator, model-registry | Raw + transcoded video, frame manifests, model artifacts, reports. | Cheap, durable, large-blob friendly. |

## 2. Data Domains

### 2.1 Operational (PostgreSQL)
Transactional entities and their relationships (see [`../diagrams/er-core.mmd`](../diagrams/er-core.mmd)):
`Organization`, `Team`, `Athlete`, `User`, `Match`, `Clip`, `Analysis`, `AnalysisStage`,
`Report`. Medical data is isolated in a separate schema with stricter access control and
encryption.

### 2.2 Time-Series (TimescaleDB)
- **Sensor series:** HR, HRV, GPS position/velocity, accelerometer, gyroscope, force-plate, EMG.
- **Derived kinematics:** per-frame COM, joint angles/velocities, segment velocities.
- Keyed by `(athlete_id, analysis_id, series_type, ts)`; downsampled continuous aggregates back
  the dashboard graphs.

### 2.3 Knowledge Graph (Neo4j)
The scientific substrate. Node labels and relationships are defined in Phase 4; a preview:
`(:Athlete)-[:PERFORMED]->(:Movement)-[:RECRUITS]->(:Muscle)-[:ATTACHES_TO]->(:Bone)`,
`(:Movement)-[:LOADS]->(:Joint)-[:AT_RISK_OF]->(:Injury)`,
`(:Finding)-[:CITES]->(:Paper)`, `(:Movement)-[:EXPLAINED_BY]->(:Principle)`.

### 2.4 Vector / Evidence (Qdrant)
Chunked and embedded scientific corpus with metadata (source, doi, year, discipline, quality
tier). Retrieval is hybrid: vector similarity + metadata filters + optional graph-guided
expansion via Neo4j.

### 2.5 Blobs (Object Storage)
Content-addressed where possible. Layout convention:
`s3://athlord/{env}/{org}/{analysis_id}/{artifact_type}/...` (raw, transcoded, frames, poses,
reports).

## 3. Data Flow Through the Pipeline

```
Upload ─► Object Storage (raw)
Media ─► Object Storage (transcoded, frames) + PG (Clip rows)
Sensors ─► TimescaleDB (series)
CV chain ─► Object Storage (poses/tracks) + TimescaleDB (kinematics)
Movement Reconstruction ─► Movement Timeline (Object Storage + TS index)
Science Engines ─► TimescaleDB (curves) + emitted events
Agents ─► Findings (PG/event log) + KG writes (Neo4j) + RAG reads (Qdrant)
Reasoning/Prediction/Master ─► Explanation (PG + Object Storage)
Report Generator ─► Object Storage (report) + PG (Report row)
```

## 4. Consistency & Transactions

- Within a service: ACID transactions in PostgreSQL; Timescale writes are append-only.
- Across services: **eventual consistency** via events; the **transactional outbox** pattern
  guarantees "state change + event" atomicity (write to outbox in the same DB tx, relay to
  RabbitMQ asynchronously).
- Idempotent consumers + dedup tables prevent double-processing.

## 5. Versioning & Reproducibility

Each `Analysis` row records: dataset/version refs, model versions (from the model registry),
config hash, and pipeline code version. Re-running with the same triplet reproduces results.
The KG and RAG corpus are snapshot-versioned so historical analyses cite the corpus as it was.

## 6. Retention, Privacy, Security

- **PII / medical** data segregated, encrypted at rest, access-controlled, and auditable.
- Configurable retention per artifact type; raw video retention is org-configurable.
- Backups: PITR for PostgreSQL/Timescale; scheduled dumps for Neo4j/Qdrant; object-store
  versioning + lifecycle rules.

## 7. Migrations

- Relational: Alembic per service (each owns its migration history).
- Neo4j: versioned Cypher migration scripts.
- Qdrant: collection schema versioning with re-embedding jobs on model changes.

The concrete schemas, DDL, and migrations are produced in **Phase 3 (Database Design)** and
**Phase 4 (Knowledge Graph)**.
