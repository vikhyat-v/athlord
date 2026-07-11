# 00 — System Architecture Overview

> Athlord — Research Driven Sports Intelligence
> Phase 1 deliverable.

## 1. Purpose

This document is the entry point to Athlord's architecture. It defines the system's goals,
its major building blocks, the quality attributes that drive design decisions, and how the
pieces fit together. It is intentionally technology-light at the top and progressively adds
detail; deeper specifics live in the sibling documents in this folder.

## 2. Problem Statement

Existing sports platforms describe *what* happened (events, stats, highlights). Athlord's
differentiator is explaining *why* it happened, grounded in science and traceable to
evidence. This requires:

1. Turning raw multi-modal input (video, wearables, context) into precise physical and
   biomechanical reconstructions of movement.
2. Reasoning over those reconstructions with domain expertise from ~15 scientific fields.
3. Fusing per-domain reasoning into a single, causal, evidence-cited explanation.
4. Predicting future states (fatigue, injury risk, performance) from the same substrate.
5. Presenting all of this through research-grade, interactive visualizations.

## 3. Architectural Drivers (Quality Attributes)

| Attribute            | Requirement                                                                 |
| -------------------- | --------------------------------------------------------------------------- |
| **Scientific rigor** | Every claim must be explainable and, where possible, cite peer-reviewed evidence. |
| **Modularity**       | Each scientific/platform domain evolves independently as a bounded context. |
| **Scalability**      | CV/ML workloads are bursty and heavy; must scale horizontally and elastically. |
| **Extensibility**    | New scientific agents, sports, and data sources plug in without core rewrites. |
| **Traceability**     | Every output links back to its inputs, models, and knowledge sources.       |
| **Resilience**       | Long pipelines must tolerate partial failure and support retries/replay.    |
| **Observability**    | Full tracing across the async pipeline and the agent army.                  |
| **Reproducibility**  | Analyses are versioned (data + model + config) and re-runnable.             |

## 4. High-Level Structure (C4 — Level 1 & 2)

Athlord is organized into six macro-layers, each realized by one or more microservices.

```
┌──────────────────────────────────────────────────────────────────────────┐
│  1. INGESTION & MEDIA        Upload, transcode, frame extraction, sensors  │
├──────────────────────────────────────────────────────────────────────────┤
│  2. PERCEPTION (Computer Vision)                                           │
│     Detection · Pose · Tracking · Calibration · Movement Reconstruction    │
├──────────────────────────────────────────────────────────────────────────┤
│  3. SCIENCE ENGINES          Physics Engine · Biomechanics Engine          │
├──────────────────────────────────────────────────────────────────────────┤
│  4. SCIENTIFIC AGENT ARMY                                                  │
│     Physiology · Chemistry · Anatomy · Neuroscience · Psychology ·         │
│     Tactical · Sports Medicine · Environment                               │
├──────────────────────────────────────────────────────────────────────────┤
│  5. INTELLIGENCE CORE                                                       │
│     Knowledge Graph · RAG · Reasoning Engine · Prediction Engine ·         │
│     Master Scientific Reasoning Agent                                      │
├──────────────────────────────────────────────────────────────────────────┤
│  6. EXPERIENCE                Report Generator · API Gateway · Dashboard   │
└──────────────────────────────────────────────────────────────────────────┘
```

Cross-cutting platform services support all layers: **Identity & Access**, **Athlete &
Team Registry**, **Media Storage**, **Event Backbone**, **Model Registry**, and
**Observability**.

See the rendered diagrams in [`../diagrams/`](../diagrams/):
`c4-context.mmd`, `c4-container.mmd`, `pipeline-sequence.mmd`, `deployment.mmd`, `er-core.mmd`.

## 5. Communication Model

Athlord uses a **hybrid** communication model:

- **Synchronous (REST/gRPC)** for request/response interactions where the caller needs an
  immediate answer (e.g., API Gateway → Registry read, Dashboard → Reasoning query).
- **Asynchronous (events over RabbitMQ)** for the heavy pipeline. The analysis pipeline is a
  choreographed sequence of events: each stage consumes an event, does work, and emits the
  next event. This decouples stages, enables independent scaling, and supports replay.

The canonical event flow is documented in [`03-pipeline.md`](03-pipeline.md) and the event
contracts live in `libs/athlord-events`.

## 6. Data Architecture (Polyglot Persistence)

Each store is chosen for the shape of data it holds best:

| Store          | Role                                                                  |
| -------------- | --------------------------------------------------------------------- |
| PostgreSQL     | Transactional domain data (orgs, teams, athletes, matches, jobs).     |
| TimescaleDB    | Time-series (sensor streams, per-frame kinematics, physiology curves).|
| Neo4j          | Scientific knowledge graph and athlete/movement relationships.        |
| Qdrant         | Vector store for RAG embeddings (papers, textbooks, prior analyses).  |
| Redis          | Cache, rate limits, ephemeral job state, pub/sub for WebSockets.      |
| Object Storage | Raw + transcoded video, frames, model artifacts, generated reports.   |

Details in [`05-data-architecture.md`](05-data-architecture.md).

## 7. The Reasoning Model

The **Scientific Agent Army** produces *structured* reasoning (not prose). Each agent emits
typed findings with confidence, supporting evidence, and references into the Knowledge Graph
and RAG corpus. The **Master Scientific Reasoning Agent** consumes all agent outputs and:

- never merely summarizes,
- infers causal relationships across domains,
- answers **WHY**, **HOW**, **WHAT CAUSED IT**, **WHAT WILL HAPPEN NEXT**, **WHAT SHOULD CHANGE**.

This is elaborated in [`04-agent-army.md`](04-agent-army.md).

## 8. Deployment Topology

All services are containerized (Docker) and orchestrated by Kubernetes. GPU node pools serve
the perception and ML-heavy agents; general pools serve stateless APIs and the reasoning
layer. Data stores run as managed services or stateful sets. CI/CD is GitHub Actions.

See [`../diagrams/deployment.mmd`](../diagrams/deployment.mmd).

## 9. How to Read the Rest of Phase 1

1. [`01-principles.md`](01-principles.md) — the engineering doctrine (DDD/EDA/Clean/SOLID/DI).
2. [`02-bounded-contexts.md`](02-bounded-contexts.md) — the service map and responsibilities.
3. [`03-pipeline.md`](03-pipeline.md) — the end-to-end event-driven flow.
4. [`04-agent-army.md`](04-agent-army.md) — scientific agent design and contracts.
5. [`05-data-architecture.md`](05-data-architecture.md) — persistence and data flow.
6. [`06-tech-stack.md`](06-tech-stack.md) — chosen technologies and rationale.
7. [`07-folder-structure.md`](07-folder-structure.md) — Phase 2 physical layout.
8. [`../adr/`](../adr/) — the decisions behind all of the above.
