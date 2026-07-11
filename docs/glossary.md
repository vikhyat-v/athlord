# Domain Glossary (Ubiquitous Language)

One definition per term, used identically across code, events, APIs, and docs. Add terms here
before using them in a new context.

## Platform

- **Organization** — a customer tenant (club, federation, lab).
- **Team** — a squad within an organization; has a sport.
- **Athlete** — an individual whose performance is analyzed.
- **Athlete Profile** — anthropometrics + baselines (mass, height, physiological baselines).
- **Match** — a competitive or training event; carries environmental conditions.
- **Clip** — a video artifact belonging to a match.
- **Analysis** — one end-to-end run of the pipeline over a clip (+ sensors) for an athlete.
- **Analysis Stage** — a tracked step of an analysis with its own status.
- **Report** — a generated document/visualization payload produced by an analysis.

## Perception & Movement

- **Frame Manifest** — an ordered, addressable list of extracted frames + sampling policy.
- **Detection** — a per-frame bounding box + class + confidence for an object.
- **Pose** — 2D/3D keypoints (skeleton) for a subject in a frame.
- **Track** — a stable identity for a subject across frames.
- **Geometry** — camera calibration, depth, and field-coordinate mapping.
- **Kinematic Frame** — immutable per-timestamp world-space state (positions, velocities,
  joint angles) for a subject.
- **Movement Timeline** — the canonical, time-ordered sequence of Kinematic Frames; the
  Published Language between perception and science layers.
- **Movement** — a semantically bounded action within the timeline (e.g., a sprint, a jump).

## Science & Reasoning

- **Finding** — a structured, quantified, mechanistic, cited unit of reasoning emitted by an
  agent (see `docs/architecture/04-agent-army.md`).
- **Quantity** — a named numeric value with unit and (optional) confidence interval inside a
  Finding.
- **Causal Link** — a directed relation (`enables`, `causes`, `inhibits`, …) between findings.
- **Evidence** — a citation backing a claim: a KG node reference or a RAG source (DOI/quote).
- **Causal Chain** — a DAG over findings inferred by the Reasoning Engine.
- **Explanation** — the Master Agent's fused, five-part output: WHY, HOW, WHAT CAUSED IT, WHAT
  WILL HAPPEN NEXT, WHAT SHOULD CHANGE.
- **Prediction** — a forecast (fatigue, injury risk, performance, next action) with uncertainty.

## Knowledge & Retrieval

- **Knowledge Graph (KG)** — the scientific graph linking athletes, movements, muscles, bones,
  joints, injuries, principles, and papers.
- **Principle** — a scientific law/model node (e.g., Newton's 2nd law, ATP-PC energy system).
- **RAG Corpus** — the versioned, embedded body of scientific literature and textbooks.

## Architecture

- **Bounded Context** — a domain boundary with its own model; one per service.
- **Published Language** — the shared, versioned event/DTO schemas in `libs/`.
- **Saga** — the orchestrated, compensatable transaction spanning pipeline stages.
- **Port / Adapter** — an interface (port) and its concrete implementation (adapter) per Clean
  Architecture.
- **Agent Registry** — the catalog of deployed scientific agents and their capabilities.
