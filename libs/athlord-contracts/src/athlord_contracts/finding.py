"""The ``Finding`` contract emitted by every scientific agent.

A finding is structured reasoning: quantified, mechanistic, causally linked, and cited. This
uniform shape is what lets the Master Agent fuse arbitrary agents without per-domain code
(see ADR 0004 and ``docs/architecture/04-agent-army.md``).
"""

from __future__ import annotations

from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from athlord_science_kernel import Quantity


class TimeSpan(BaseModel):
    """A half-open time interval within a Movement Timeline, in milliseconds."""

    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)


class Relation(str, Enum):
    """Directed causal relation between two findings."""

    ENABLES = "enables"
    CAUSES = "causes"
    INHIBITS = "inhibits"
    MODULATES = "modulates"
    PRECEDES = "precedes"


class CausalLink(BaseModel):
    """A directed edge asserting that one finding relates causally to another."""

    cause_ref: str
    effect_ref: str
    relation: Relation


class EvidenceType(str, Enum):
    """Source type backing a claim."""

    RAG = "rag"
    KNOWLEDGE_GRAPH = "kg"


class Evidence(BaseModel):
    """A citation supporting a finding: a RAG source or a knowledge-graph node."""

    type: EvidenceType
    ref: str
    quote: str | None = None


class Finding(BaseModel):
    """A single unit of structured scientific reasoning produced by an agent.

    Attributes:
        finding_id: Unique id; also used as an anchor for causal links.
        domain: The scientific domain that produced it (e.g. ``"physiology"``).
        subject_ref: What the finding is about (track/movement/joint reference).
        time_span: When within the timeline it applies.
        claim: A concise natural-language statement of the finding.
        quantities: Quantified measurements supporting the claim.
        mechanism: The causal mechanism explaining *why* the claim holds.
        causal_links: Edges to other findings expressing cross-domain causality.
        confidence: Agent confidence in ``[0, 1]``.
        evidence: Citations (RAG/KG) supporting the claim.
        assumptions: Explicit assumptions the finding depends on.
    """

    finding_id: UUID = Field(default_factory=uuid4)
    domain: str
    subject_ref: str
    time_span: TimeSpan
    claim: str
    quantities: list[Quantity] = Field(default_factory=list)
    mechanism: str
    causal_links: list[CausalLink] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: list[Evidence] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
