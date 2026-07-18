"""Athlord API and cross-service DTO contracts (Published Language for REST).

These Pydantic models are the single source of truth for request/response shapes and for the
structured ``Finding`` produced by scientific agents. OpenAPI (via FastAPI) and the frontend's
generated TypeScript types both derive from these models, so contracts never drift.
"""

from athlord_contracts.analysis import AnalysisRequest, AnalysisStatus, Explanation
from athlord_contracts.finding import CausalLink, Evidence, Finding, TimeSpan

__all__ = [
    "AnalysisRequest",
    "AnalysisStatus",
    "CausalLink",
    "Evidence",
    "Explanation",
    "Finding",
    "TimeSpan",
]
__version__ = "0.1.0"
