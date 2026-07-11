# 02 — Bounded Contexts & Service Map

Athlord is decomposed into bounded contexts. Each context maps to one deployable microservice
(a directory under `services/`). Contexts own their data and expose behavior via events and/or
APIs. Shared meaning crosses boundaries only through the **Published Language** in
`libs/athlord-contracts` (API DTOs) and `libs/athlord-events` (event schemas).

## 1. Context Groups

### A. Platform Contexts (support the whole system)

| Context | Service | Responsibility |
| ------- | ------- | -------------- |
| API Gateway & BFF | `services/api-gateway` | AuthN/Z, routing, rate limiting, WebSockets, dashboard BFF. |
| Identity & Access | `services/identity` | Users, orgs, teams, roles, permissions, tokens. |
| Athlete Registry | `services/registry` | Athletes, teams, matches, historical profiles, medical linkage. |
| Media | `services/media` | Upload, transcode, frame extraction, object-storage lifecycle. |
| Sensor Ingest | `services/sensor-ingest` | Wearables/IMU/HR/GPS/force-plate/EMG normalization to time series. |
| Analysis Orchestrator | `services/orchestrator` | Saga state, stage sequencing, retries, timeouts, replay. |
| Notifications | `services/notifications` | Email/push/in-app + WebSocket fan-out. |

### B. Perception Contexts (Computer Vision)

| Context | Service | Responsibility |
| ------- | ------- | -------------- |
| Detection | `services/cv-detection` | Athlete/ball/equipment/field detection (YOLO, RT-DETR, SAM2). |
| Pose Estimation | `services/cv-pose` | 2D/3D pose, skeleton & joint extraction (MediaPipe, MMPose, OpenPose). |
| Tracking | `services/cv-tracking` | Player/ball tracking, re-ID, occlusion handling (ByteTrack, DeepSORT). |
| Calibration & Geometry | `services/cv-geometry` | Camera calibration, depth, field coordinates, multi-camera fusion. |
| Movement Reconstruction | `services/movement-reconstruction` | Fuse perception into a canonical **Movement Timeline** in world coordinates. |

### C. Science Engines (deterministic computation)

| Context | Service | Responsibility |
| ------- | ------- | -------------- |
| Physics Engine | `services/physics-engine` | Kinematics/kinetics: velocity, force, torque, momentum, GRF, COM, energy. |
| Biomechanics Engine | `services/biomechanics-engine` | Joint angles/velocities, stride, cadence, symmetry, efficiency. |

### D. Scientific Agent Army (domain reasoning)

Each is a service exposing the common `ScientificAgent` port and emitting structured `Finding`s.

| Context | Service |
| ------- | ------- |
| Physiology | `services/agent-physiology` |
| Chemistry / Bioenergetics | `services/agent-chemistry` |
| Anatomy | `services/agent-anatomy` |
| Neuroscience | `services/agent-neuroscience` |
| Psychology | `services/agent-psychology` |
| Tactical Intelligence | `services/agent-tactical` |
| Sports Medicine | `services/agent-sports-medicine` |
| Environment | `services/agent-environment` |

### E. Intelligence Core

| Context | Service | Responsibility |
| ------- | ------- | -------------- |
| Knowledge Graph | `services/knowledge-graph` | Scientific graph over athletes, movements, muscles, bones, joints, injuries, papers. |
| RAG / Evidence | `services/rag-evidence` | Retrieval over PubMed/OpenAlex/textbooks; citations for every claim. |
| Reasoning Engine | `services/reasoning-engine` | Causal inference over findings + graph + evidence. |
| Prediction Engine | `services/prediction-engine` | Fatigue, injury risk, performance, next-action forecasting. |
| Master Intelligence Agent | `services/master-agent` | Fuses everything into the final causal explanation. |

### F. Experience

| Context | Service | Responsibility |
| ------- | ------- | -------------- |
| Report Generator | `services/report-generator` | Composes scientific reports & visualizations payloads. |
| Dashboard | `frontend/` | Next.js app: interactive video, overlays, graphs, reports. |

## 2. Context Map (relationships)

```
Identity ──(Customer/Supplier)──► API Gateway ──► [all downstream via events/APIs]
Media ──emits VideoIngested──► Orchestrator ──drives──► Perception ──► Science Engines
Sensor Ingest ──time series──► Physics/Biomechanics + Agents
Perception ──ACL──► Movement Reconstruction ──Published Language (Movement Timeline)──►
    Science Engines ──► Agent Army ──Finding[]──► Master Agent
Knowledge Graph & RAG ──Shared Kernel (science ontology)──► Agents + Reasoning + Master
Reasoning + Prediction ──► Master Agent ──► Report Generator ──► Dashboard
```

Patterns used:
- **Published Language:** event & DTO schemas in `libs/`.
- **Anti-Corruption Layer:** Movement Reconstruction shields downstream from CV model quirks.
- **Shared Kernel:** the science ontology / graph vocabulary shared by Agents, Reasoning, RAG.
- **Customer/Supplier:** Identity → Gateway; Registry → most read-side consumers.

## 3. Ownership & Independence Rules

1. A service owns its schema/store; no cross-service database access.
2. Cross-context reads happen via API or via events that carry needed data.
3. Every context is independently deployable, testable, and scalable.
4. Adding a new scientific agent requires **no changes** to the Master Agent — it discovers
   agents through the agent registry and consumes the generic `Finding` contract (OCP + LSP).

## 4. Mapping to Phase 2

Every service listed here has a corresponding scaffolded directory under `services/` with a
`README.md`, a `pyproject.toml`, and the Clean Architecture package skeleton. See
[`07-folder-structure.md`](07-folder-structure.md).
