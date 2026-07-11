# ADR 0003 — Polyglot Persistence

- **Status:** Accepted
- **Date:** 2026-07-11
- **Deciders:** Database Architect, Knowledge Graph Engineer, Data Scientist

## Context

Athlord's data spans transactional entities, high-rate time series, a densely connected
scientific knowledge graph, vector embeddings for RAG, ephemeral cache/state, and large media
blobs. No single database serves all of these well.

## Decision

Adopt **polyglot persistence** with each store matched to its access pattern (see
`docs/architecture/05-data-architecture.md`): PostgreSQL (operational), TimescaleDB (time
series), Neo4j (knowledge graph), Qdrant (vectors), Redis (cache/pub-sub), Object Storage
(blobs). Each service owns its store; no cross-service DB access. Cross-store consistency is
eventual, via events and the transactional outbox.

## Consequences

- **+** Best-fit performance and query models per data shape; independent scaling.
- **−** Operational surface (backups, migrations, monitoring per store) and no cross-store joins.
- Mitigations: per-service migration tooling, snapshot-versioned KG/RAG corpora for
  reproducibility, and a data catalog documenting ownership.

## Alternatives Considered

- **Single PostgreSQL (with extensions) for everything:** pgvector + graph emulation possible but
  weaker for multi-hop traversal and ANN at scale. Rejected; revisit for small deployments.
