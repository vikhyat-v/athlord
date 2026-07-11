"""Single source of truth for Athlord's service catalog.

Each entry captures a bounded context's layer, purpose, the pipeline events it consumes and
emits, and (for scientific services) the phenomena it studies. Used by
``generate_services.py`` to produce per-service scaffolding and by docs tooling. Keeping this
in one file prevents the service map from drifting across READMEs.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ServiceSpec:
    """Specification of one Athlord microservice (bounded context)."""

    name: str
    layer: str
    purpose: str
    consumes: list[str] = field(default_factory=list)
    emits: list[str] = field(default_factory=list)
    studies: list[str] = field(default_factory=list)
    stores: list[str] = field(default_factory=list)


CATALOG: list[ServiceSpec] = [
    # ---- Platform ----
    ServiceSpec(
        "api-gateway", "Platform",
        "Edge for the dashboard: authentication/authorization, routing, rate limiting, "
        "WebSocket fan-out, and a backend-for-frontend aggregation layer.",
        consumes=["ReportGenerated", "AnalysisCompleted", "AnalysisFailed"],
        emits=["AnalysisRequested"], stores=["Redis"],
    ),
    ServiceSpec(
        "identity", "Platform",
        "Users, organizations, teams, roles, permissions, and token issuance (OAuth2/OIDC).",
        stores=["PostgreSQL"],
    ),
    ServiceSpec(
        "registry", "Platform",
        "Athletes, teams, matches, historical profiles, and medical-record linkage.",
        stores=["PostgreSQL"],
    ),
    ServiceSpec(
        "media", "Platform",
        "Video upload, transcoding, frame extraction, and object-storage lifecycle.",
        consumes=["AnalysisRequested"],
        emits=["VideoIngested", "FramesExtracted"], stores=["Object Storage", "PostgreSQL"],
    ),
    ServiceSpec(
        "sensor-ingest", "Platform",
        "Normalize wearable/device streams (HR, GPS, IMU, EMG, force plates, mocap) into "
        "time series aligned to the movement timeline.",
        stores=["TimescaleDB"],
    ),
    ServiceSpec(
        "orchestrator", "Platform",
        "Saga owner for each analysis: stage sequencing, timeouts, retries, compensation, "
        "and replay across the event-driven pipeline.",
        consumes=["AnalysisRequested", "VideoIngested", "FramesExtracted",
                  "MovementReconstructed", "PhysicsComputed", "BiomechanicsComputed",
                  "AgentFindingsReady", "CausalChainInferred", "PredictionsReady",
                  "ExplanationComposed", "ReportGenerated"],
        emits=["AnalysisCompleted", "AnalysisFailed"], stores=["PostgreSQL", "Redis"],
    ),
    ServiceSpec(
        "notifications", "Platform",
        "Email/push/in-app notifications and WebSocket progress relay.",
        consumes=["AnalysisCompleted", "AnalysisFailed", "ReportGenerated"], stores=["Redis"],
    ),
    # ---- Perception ----
    ServiceSpec(
        "cv-detection", "Perception",
        "Detect athletes, ball, equipment, and field regions per frame (YOLO, RT-DETR, SAM2).",
        consumes=["FramesExtracted"], emits=["ObjectsDetected"],
        studies=["Athlete detection", "Ball detection", "Equipment detection",
                 "Field detection", "Video segmentation", "Motion segmentation"],
    ),
    ServiceSpec(
        "cv-pose", "Perception",
        "2D/3D pose, skeleton, and joint extraction (MediaPipe, MMPose, OpenPose).",
        consumes=["ObjectsDetected"], emits=["PosesEstimated"],
        studies=["Pose estimation", "3D pose", "Skeleton extraction", "Joint detection"],
    ),
    ServiceSpec(
        "cv-tracking", "Perception",
        "Player and ball tracking, re-identification, occlusion handling (ByteTrack, DeepSORT).",
        consumes=["ObjectsDetected", "PosesEstimated"], emits=["TracksResolved"],
        studies=["Player tracking", "Ball tracking", "Occlusion handling",
                 "Temporal modeling", "Trajectory prediction"],
    ),
    ServiceSpec(
        "cv-geometry", "Perception",
        "Camera calibration, depth estimation, field coordinates, multi-camera fusion.",
        consumes=["FramesExtracted", "ObjectsDetected"], emits=["GeometryResolved"],
        studies=["Camera calibration", "Depth estimation", "Field coordinates",
                 "Multi-camera fusion"],
    ),
    ServiceSpec(
        "movement-reconstruction", "Perception",
        "Anti-corruption layer that fuses detections, poses, tracks, and geometry into the "
        "canonical world-space Movement Timeline consumed by all science layers.",
        consumes=["PosesEstimated", "TracksResolved", "GeometryResolved"],
        emits=["MovementReconstructed"], stores=["Object Storage", "TimescaleDB"],
        studies=["Movement reconstruction", "Action recognition", "Event recognition",
                 "Structured movement timeline"],
    ),
    # ---- Science Engines ----
    ServiceSpec(
        "physics-engine", "Science Engine",
        "Deterministic Newtonian analysis of the movement timeline; emits quantified findings.",
        consumes=["MovementReconstructed"], emits=["PhysicsComputed", "AgentFindingsReady"],
        stores=["TimescaleDB"],
        studies=["Velocity", "Acceleration", "Deceleration", "Momentum", "Impulse", "Force",
                 "Torque", "Angular momentum", "Rotational motion", "Projectile motion",
                 "Energy transfer", "Mechanical work", "Power", "Center of mass",
                 "Ground reaction force", "Friction", "Elasticity", "Collision",
                 "Impact forces", "Stability", "Balance", "Equilibrium", "Inertia",
                 "Newtonian mechanics", "Rigid body dynamics"],
    ),
    ServiceSpec(
        "biomechanics-engine", "Science Engine",
        "Deterministic biomechanical analysis of joints and gait; emits quantified findings.",
        consumes=["MovementReconstructed", "PhysicsComputed"],
        emits=["BiomechanicsComputed", "AgentFindingsReady"], stores=["TimescaleDB"],
        studies=["Movement quality", "Joint angles", "Joint velocity", "Joint acceleration",
                 "Stride length", "Stride frequency", "Cadence", "Ground contact time",
                 "Hip extension", "Hip rotation", "Pelvic stability", "Knee flexion",
                 "Ankle dorsiflexion", "Foot strike", "Running economy",
                 "Change of direction", "Agility", "Landing", "Takeoff", "Jump height",
                 "Movement efficiency", "Movement symmetry", "Movement variability",
                 "Mechanical efficiency"],
    ),
    # ---- Scientific Agent Army ----
    ServiceSpec(
        "agent-physiology", "Agent Army",
        "Physiological interpretation of effort, energy systems, fatigue, and recovery.",
        consumes=["MovementReconstructed", "PhysicsComputed", "BiomechanicsComputed"],
        emits=["AgentFindingsReady"], stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["Heart rate", "HRV", "VO2 max", "Oxygen consumption", "Respiration",
                 "Cardiac output", "Blood flow", "ATP", "ATP-PC", "Aerobic system",
                 "Anaerobic system", "Lactate", "Recovery", "Sleep", "Hydration",
                 "Nutrition", "Hormones", "Fatigue", "Muscle fiber recruitment",
                 "Energy systems", "Homeostasis"],
    ),
    ServiceSpec(
        "agent-chemistry", "Agent Army",
        "Bioenergetic and biochemical basis of the observed effort.",
        consumes=["MovementReconstructed", "PhysicsComputed", "BiomechanicsComputed"],
        emits=["AgentFindingsReady"], stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["ATP synthesis", "Glycolysis", "Citric acid cycle",
                 "Oxidative phosphorylation", "Electrolytes", "Hydrogen ions",
                 "Lactate chemistry", "Glycogen", "Protein synthesis", "Ion channels",
                 "Calcium", "Sodium", "Potassium", "Magnesium", "Hormones",
                 "Neurotransmitters", "Enzyme kinetics", "Metabolism"],
    ),
    ServiceSpec(
        "agent-anatomy", "Agent Army",
        "Musculoskeletal structures, chains, and loading engaged by the movement.",
        consumes=["MovementReconstructed", "BiomechanicsComputed"],
        emits=["AgentFindingsReady"], stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["Bones", "Muscles", "Ligaments", "Tendons", "Cartilage", "Fascia", "Joints",
                 "Muscle chains", "Origin", "Insertion", "Muscle recruitment",
                 "Movement chains", "Joint loading", "Connective tissue"],
    ),
    ServiceSpec(
        "agent-neuroscience", "Agent Army",
        "Neural control, motor planning, and sensorimotor processing behind the action.",
        consumes=["MovementReconstructed", "BiomechanicsComputed"],
        emits=["AgentFindingsReady"], stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["Motor cortex", "Premotor cortex", "Cerebellum", "Basal ganglia",
                 "Spinal cord", "Motor units", "Reaction time", "Motor planning",
                 "Visual processing", "Prediction", "Coordination", "Motor learning",
                 "Reflexes", "Neural adaptation", "Attention", "Working memory",
                 "Sensory integration"],
    ),
    ServiceSpec(
        "agent-psychology", "Agent Army",
        "Psychological and emotional state shaping decision-making and execution.",
        consumes=["MovementReconstructed"], emits=["AgentFindingsReady"],
        stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["Stress", "Confidence", "Motivation", "Attention", "Flow state", "Anxiety",
                 "Pressure", "Fear", "Emotional regulation", "Decision bias",
                 "Risk perception", "Competitive state", "Cognitive load", "Resilience",
                 "Self efficacy"],
    ),
    ServiceSpec(
        "agent-tactical", "Agent Army",
        "Tactical and game-theoretic value of the action within the match context.",
        consumes=["MovementReconstructed", "TracksResolved"], emits=["AgentFindingsReady"],
        stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["Formation", "Shape", "Passing lanes", "Decision trees", "Game theory",
                 "Expected value", "Space creation", "Pressure", "Transitions",
                 "Opponent weakness", "Player positioning", "Scanning", "Passing decisions",
                 "Shot selection", "Possession"],
    ),
    ServiceSpec(
        "agent-sports-medicine", "Agent Army",
        "Injury risk, tissue stress, and load-management implications of the movement.",
        consumes=["MovementReconstructed", "PhysicsComputed", "BiomechanicsComputed"],
        emits=["AgentFindingsReady"], stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["Joint stress", "Muscle stress", "Fatigue", "Recovery", "Injury mechanisms",
                 "ACL risk", "Hamstring risk", "Ankle risk", "Overuse", "Load management",
                 "Movement dysfunction"],
    ),
    ServiceSpec(
        "agent-environment", "Agent Army",
        "Environmental modifiers acting on performance and physiology.",
        consumes=["MovementReconstructed"], emits=["AgentFindingsReady"],
        stores=["Neo4j (read)", "Qdrant (read)"],
        studies=["Weather", "Wind", "Humidity", "Altitude", "Temperature", "Ground surface",
                 "Lighting", "Noise", "Crowd", "Travel fatigue"],
    ),
    # ---- Intelligence Core ----
    ServiceSpec(
        "knowledge-graph", "Intelligence Core",
        "Scientific graph linking athletes, movements, muscles, bones, joints, injuries, "
        "principles, and research papers; links findings to graph nodes.",
        consumes=["AgentFindingsReady"], emits=["KnowledgeLinked"], stores=["Neo4j"],
    ),
    ServiceSpec(
        "rag-evidence", "Intelligence Core",
        "Retrieval-augmented evidence over PubMed/OpenAlex/CrossRef/journals/textbooks; "
        "attaches citations to claims.",
        consumes=["AgentFindingsReady"], emits=["EvidenceRetrieved"], stores=["Qdrant"],
    ),
    ServiceSpec(
        "reasoning-engine", "Intelligence Core",
        "Causal inference over findings + graph links + evidence; builds the causal DAG and "
        "propagates uncertainty.",
        consumes=["AgentFindingsReady", "KnowledgeLinked", "EvidenceRetrieved"],
        emits=["CausalChainInferred"], stores=["Neo4j (read)"],
    ),
    ServiceSpec(
        "prediction-engine", "Intelligence Core",
        "Forecasts fatigue, injury risk, performance trajectory, and next action.",
        consumes=["CausalChainInferred", "PhysicsComputed", "BiomechanicsComputed"],
        emits=["PredictionsReady"], stores=["TimescaleDB (read)"],
    ),
    ServiceSpec(
        "master-agent", "Intelligence Core",
        "The brain: fuses all findings, causal chain, evidence, and predictions into a "
        "five-part causal explanation (WHY/HOW/CAUSE/NEXT/CHANGE) via a LangGraph workflow.",
        consumes=["CausalChainInferred", "PredictionsReady", "EvidenceRetrieved",
                  "KnowledgeLinked"],
        emits=["ExplanationComposed"], stores=["Neo4j (read)", "Qdrant (read)"],
    ),
    # ---- Experience ----
    ServiceSpec(
        "report-generator", "Experience",
        "Composes scientific reports and visualization payloads from the explanation.",
        consumes=["ExplanationComposed"], emits=["ReportGenerated"],
        stores=["Object Storage", "PostgreSQL"],
    ),
]


def by_name(name: str) -> ServiceSpec:
    """Return the :class:`ServiceSpec` with the given name.

    Args:
        name: The service directory name.

    Raises:
        KeyError: If no service with that name exists.
    """

    for spec in CATALOG:
        if spec.name == name:
            return spec
    raise KeyError(name)
