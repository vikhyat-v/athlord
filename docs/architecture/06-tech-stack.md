# 06 — Technology Stack & Rationale

Each choice is justified against Athlord's drivers (scientific rigor, modularity, scalability,
traceability, reproducibility). Binding technology decisions are also captured as ADRs.

## 1. Backend Platform

| Tech | Role | Rationale |
| ---- | ---- | --------- |
| **Python 3.12** | Primary language | Ecosystem for CV/ML/science; team fluency. |
| **FastAPI** | Service/API framework | Async, Pydantic-typed contracts, OpenAPI out of the box. |
| **Pydantic v2** | DTOs / validation | Enforces Published Language; fast validation. |
| **Celery** | Distributed task queue | Mature, GPU-worker friendly, retries/routing. |
| **RabbitMQ** | Event backbone | Reliable routing, DLQ, well-suited to choreography. |
| **Redis** | Cache / pub-sub / ephemeral state | Speed + pub/sub for WebSockets and progress. |
| **gRPC** (selective) | Low-latency internal calls | For hot synchronous paths where REST overhead matters. |

## 2. AI / Computer Vision

| Tech | Role |
| ---- | ---- |
| **PyTorch** | Primary DL framework (detection, pose, custom models). |
| **TensorFlow** | Supported for specific pretrained models where PyTorch ports are weaker. |
| **OpenCV** | Classical CV, calibration, frame ops. |
| **MediaPipe** | Fast on-device-style pose/landmarks for quick passes. |
| **YOLO / RT-DETR** | Object detection (athletes, ball, equipment). |
| **SAM2** | Segmentation / masks / field & object isolation. |
| **OpenPose / MMPose** | High-fidelity 2D/3D pose & skeleton. |
| **ByteTrack / DeepSORT** | Multi-object tracking & re-ID. |
| **Whisper** | Audio/commentary transcription (context signal). |

## 3. Agents, RAG & Reasoning

| Tech | Role |
| ---- | ---- |
| **LangGraph** | Stateful graph for the Master Agent's reasoning workflow. |
| **CrewAI / AutoGen** | Multi-agent deliberation where cross-domain debate helps. |
| **LlamaIndex / Haystack** | RAG orchestration, retrievers, ingestion pipelines. |
| **Sentence-Transformers** | Embeddings for the scientific corpus. |

## 4. Data Stores

| Tech | Role | Rationale |
| ---- | ---- | --------- |
| **PostgreSQL** | Operational/transactional data | ACID, relational integrity. |
| **TimescaleDB** | Time-series | Postgres-native hypertables + aggregates. |
| **Neo4j** | Knowledge graph | Native multi-hop traversal for causal queries. |
| **Qdrant** | Vector DB | ANN + payload filtering for hybrid RAG. |
| **Redis** | Cache/pub-sub | In-memory latency. |
| **MinIO / S3** | Object storage | Durable large-blob storage. |

## 5. Frontend

| Tech | Role |
| ---- | ---- |
| **Next.js + React + TypeScript** | Dashboard app, SSR/streaming, typed UI. |
| **Tailwind CSS** | Design system / styling. |
| **Three.js + WebGL** | 3D skeleton, force vectors, biomechanics visualizations. |
| **D3.js** | Data-dense graphs (kinematics, fatigue, decision timeline). |

## 6. Platform & DevOps

| Tech | Role |
| ---- | ---- |
| **Docker** | Containerization of every service. |
| **Kubernetes** | Orchestration; GPU + CPU node pools; HPA. |
| **GitHub Actions** | CI/CD: lint, type-check, test, build, scan, deploy. |
| **OpenTelemetry + Prometheus + Grafana** | Tracing, metrics, dashboards. |
| **Loki / ELK** | Log aggregation. |
| **Terraform / Helm** | Infra-as-code and release packaging. |

## 7. Testing & Quality

| Tech | Role |
| ---- | ---- |
| **pytest** | Unit/integration tests. |
| **testcontainers** | Real Postgres/Neo4j/Qdrant/RabbitMQ in integration tests. |
| **schemathesis** | Contract testing against OpenAPI. |
| **ruff / black / mypy** | Lint, format, strict typing. |
| **pytest-benchmark** | CV/ML stage benchmarks. |
| **Playwright** | Frontend E2E. |

## 8. Language Boundaries

Python is the backend/AI lingua franca; TypeScript is the frontend. Shared contracts are
generated from a single source of truth: OpenAPI (from FastAPI) and JSON Schemas (from the event
library) generate TypeScript types for the frontend, so contracts never drift.

## 9. Non-Goals for the Stack

- No lock-in to a single LLM vendor: the reasoning layer abstracts model providers behind a port.
- No bespoke message format: events use JSON Schema-validated envelopes.
- No shared database across services.
