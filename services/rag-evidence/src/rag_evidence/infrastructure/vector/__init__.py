"""Qdrant vector-store bootstrap and access for rag-evidence."""

from __future__ import annotations

from rag_evidence.infrastructure.vector.qdrant import (
    PAYLOAD_INDEXES,
    ensure_collection,
)

__all__ = ["PAYLOAD_INDEXES", "ensure_collection"]
