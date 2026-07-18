"""Idempotent bootstrap of the Qdrant evidence collection.

Declares the collection's vector geometry and the payload indexes that make metadata-filtered
retrieval (by discipline, year, quality tier, DOI, or owning document) fast. ``qdrant_client``
is imported lazily inside the function so this module — and the payload-index declaration it
exposes — can be imported and tested without the client installed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from rag_evidence.infrastructure.config import QdrantSettings

if TYPE_CHECKING:  # pragma: no cover - typing only
    from qdrant_client import QdrantClient

PAYLOAD_INDEXES: Final[dict[str, str]] = {
    "document_id": "keyword",
    "discipline": "keyword",
    "quality_tier": "keyword",
    "doi": "keyword",
    "source": "keyword",
    "year": "integer",
}
"""Payload fields indexed in Qdrant for filtered retrieval, mapped to their schema type."""


def _distance(name: str):  # type: ignore[no-untyped-def]
    """Resolve a distance-metric name to the qdrant enum (case-insensitive)."""
    from qdrant_client.models import Distance

    return {
        "cosine": Distance.COSINE,
        "dot": Distance.DOT,
        "euclid": Distance.EUCLID,
    }[name.lower()]


def ensure_collection(client: QdrantClient, settings: QdrantSettings) -> bool:
    """Ensure the evidence collection and its payload indexes exist.

    Idempotent: if the collection already exists it is left untouched and only missing payload
    indexes are added. Safe to call on every service start-up.

    Args:
        client: A connected :class:`qdrant_client.QdrantClient`.
        settings: Qdrant configuration (collection name, vector size, distance).

    Returns:
        ``True`` if the collection was created by this call, ``False`` if it already existed.
    """
    from qdrant_client.models import PayloadSchemaType, VectorParams

    created = False
    if not client.collection_exists(settings.collection):
        client.create_collection(
            collection_name=settings.collection,
            vectors_config=VectorParams(
                size=settings.vector_size, distance=_distance(settings.distance)
            ),
        )
        created = True

    schema_by_name = {
        "keyword": PayloadSchemaType.KEYWORD,
        "integer": PayloadSchemaType.INTEGER,
    }
    for field_name, schema_name in PAYLOAD_INDEXES.items():
        client.create_payload_index(
            collection_name=settings.collection,
            field_name=field_name,
            field_schema=schema_by_name[schema_name],
        )
    return created
