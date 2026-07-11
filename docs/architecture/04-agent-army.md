# 04 — Scientific Agent Army & Reasoning Model

The Agent Army is the scientific heart of Athlord. Each agent is a domain expert that turns
physical/biomechanical facts + context into **structured, evidence-backed reasoning**. The
Master Scientific Reasoning Agent fuses these into a single causal explanation.

## 1. The `ScientificAgent` Port

Every agent — regardless of discipline — implements one interface (LSP + ISP). This lets the
Master Agent and orchestrator treat agents uniformly and lets new agents plug in via a registry
(OCP).

```python
class ScientificAgent(Protocol):
    domain: str                      # e.g. "physiology"
    version: str

    def capabilities(self) -> AgentCapabilities: ...
    async def analyze(self, ctx: AnalysisContext) -> list[Finding]: ...
```

- `AnalysisContext` is a read-only bundle: the Movement Timeline, physics output, biomechanics
  output, aligned sensor series, athlete profile, and environment context.
- Agents are **stateless**; all inputs arrive in the context, all outputs are `Finding`s.

## 2. The `Finding` Contract (Structured Reasoning)

Agents never return prose. They return typed findings so downstream reasoning is machine-usable.

```jsonc
{
  "finding_id": "uuid",
  "domain": "physiology",
  "subject_ref": "track:7 | movement:sprint#12 | joint:knee_R",
  "time_span": { "start_ms": 1200, "end_ms": 3400 },
  "claim": "Primary energy contribution was the ATP-PC system.",
  "quantities": [
    { "name": "estimated_pcr_depletion", "value": 0.62, "unit": "fraction", "ci": [0.5, 0.72] }
  ],
  "mechanism": "Sub-6s maximal effort → phosphocreatine hydrolysis dominates ATP resynthesis.",
  "causal_links": [
    { "cause": "finding:neuro#recruitment", "effect": "this", "relation": "enables" }
  ],
  "confidence": 0.81,
  "evidence": [ { "type": "rag", "ref": "doi:10.xxxx", "quote": "..." },
                { "type": "kg",  "ref": "node:EnergySystem/ATP-PC" } ],
  "assumptions": ["mass=78kg", "no prior fatigue in last 90s"]
}
```

Key properties: **quantified** (with uncertainty), **mechanistic** (states the *why*),
**linked** (causal edges to other findings), and **cited** (KG + RAG evidence).

## 3. Agent Roster & Scope

Each agent's detailed scope (the study lists from the brief) is documented in its service README.
Summary:

| Agent | Studies (representative) |
| ----- | ------------------------ |
| Physics Engine* | velocity, acceleration, force, torque, momentum, GRF, COM, energy, collisions. |
| Biomechanics Engine* | joint angles/velocities, stride, cadence, GCT, symmetry, efficiency. |
| Physiology | HR/HRV, VO₂max, energy systems, lactate, fatigue, recovery, fiber recruitment. |
| Chemistry | ATP synthesis, glycolysis, Krebs, ox-phos, electrolytes, enzyme kinetics. |
| Anatomy | bones, muscles, tendons, joints, muscle chains, origin/insertion, loading. |
| Neuroscience | motor cortex, cerebellum, motor units, reaction time, motor planning, learning. |
| Psychology | stress, confidence, attention, flow, anxiety, decision bias, cognitive load. |
| Tactical | formation, passing lanes, game theory, expected value, space, transitions. |
| Sports Medicine | joint/muscle stress, ACL/hamstring/ankle risk, overuse, load management. |
| Environment | weather, wind, humidity, altitude, surface, lighting, noise, travel fatigue. |

\* Physics and Biomechanics are deterministic **engines** (Science Engines layer) that also emit
`Finding`s, so the Master Agent treats them uniformly with the reasoning agents.

## 4. Agent Internals (Clean Architecture)

Within each agent service:

- **Domain:** the scientific model (formulas, ontologies, thresholds, physiological models).
- **Application:** the `analyze` use case; orchestrates domain models + evidence retrieval.
- **Adapters:** inbound event consumer (`MovementReconstructed`/`PhysicsComputed`/…), outbound
  KG client, RAG client, and optional ML model runners.
- **Infrastructure:** DI, config, model loading.

Agents may be **analytical** (closed-form science), **ML-based** (learned models), or **LLM-
assisted** (LLM reasons over retrieved evidence and structured inputs, constrained to emit valid
`Finding`s). The port hides which.

## 5. Master Scientific Reasoning Agent

The Master Agent is the brain. It receives every agent's `Finding[]`, the causal chain from the
Reasoning Engine, graph links, evidence, and predictions.

Rules (from the mission):

- **Never summarize.** It builds a *causal narrative*, not a digest.
- **Infer causal relationships** across domains (e.g., neuro recruitment → mechanical force →
  physiological cost → fatigue → tactical consequence).
- Always answers the five questions:
  1. **WHY** did it happen?
  2. **HOW** did it happen (mechanism chain)?
  3. **WHAT CAUSED IT** (root causes)?
  4. **WHAT WILL HAPPEN NEXT** (predictions)?
  5. **WHAT SHOULD CHANGE** (recommendations)?

Implementation: a **LangGraph** state machine over a typed reasoning state. Nodes: (a) validate &
normalize findings, (b) resolve conflicts across agents by confidence + evidence, (c) build a
causal DAG, (d) attach evidence/citations, (e) generate the five-part explanation, (f) self-
critique against evidence (guardrail: no uncited strong claims). CrewAI/AutoGen may back multi-
agent deliberation where cross-domain debate improves inference.

## 6. Conflict Resolution & Uncertainty

- Findings carry confidence + CIs; the Reasoning Engine propagates uncertainty along causal edges.
- Conflicting findings (e.g., two agents disagree on fatigue cause) are surfaced with both
  hypotheses ranked by evidence strength, never silently dropped.
- The final explanation exposes confidence and links every strong claim to evidence.

## 7. Extensibility

Register a new agent by: (1) implementing `ScientificAgent`, (2) declaring capabilities in the
**agent registry**, (3) deploying the service. The orchestrator auto-includes it in the fan-out
and the Master Agent consumes its `Finding`s with zero changes. This satisfies Open/Closed at the
platform level.
