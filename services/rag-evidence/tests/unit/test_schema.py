"""Schema-shape and Qdrant-bootstrap tests for rag-evidence (no live services required)."""

from __future__ import annotations

from rag_evidence.infrastructure.config import QdrantSettings
from rag_evidence.infrastructure.db import models
from rag_evidence.infrastructure.db.base import Base
from rag_evidence.infrastructure.vector import PAYLOAD_INDEXES


def test_catalog_tables_registered_in_rag_schema() -> None:
    assert set(Base.metadata.tables.keys()) == {"rag.documents", "rag.chunks"}


def test_document_ingestion_is_idempotent_by_source_and_external_id() -> None:
    uniques = {
        tuple(sorted(c.name for c in con.columns))
        for con in models.Document.__table__.constraints
        if con.__class__.__name__ == "UniqueConstraint"
    }
    assert ("external_id", "source") in uniques


def test_chunk_links_to_qdrant_point_uniquely() -> None:
    uniques = {
        tuple(sorted(c.name for c in con.columns))
        for con in models.Chunk.__table__.constraints
        if con.__class__.__name__ == "UniqueConstraint"
    }
    assert ("qdrant_point_id",) in uniques
    assert ("document_id", "ordinal") in uniques


def test_documents_indexed_for_filtered_retrieval() -> None:
    indexed = {c.name for c in models.Document.__table__.columns if c.index}
    assert {"doi", "year", "discipline", "quality_tier"} <= indexed


def test_qdrant_payload_indexes_cover_filter_fields() -> None:
    assert {"discipline", "quality_tier", "doi", "year", "document_id"} <= set(PAYLOAD_INDEXES)
    assert PAYLOAD_INDEXES["year"] == "integer"


def test_qdrant_settings_defaults() -> None:
    settings = QdrantSettings()
    assert settings.collection == "evidence_chunks"
    assert settings.vector_size == 1024
    assert settings.distance == "Cosine"
