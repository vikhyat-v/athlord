"""SQLAlchemy models for the RAG corpus catalog (PostgreSQL schema ``rag``).

The relational catalog is the system of record for provenance and citations; the actual vectors
live in Qdrant. Each :class:`Chunk` row carries the ``qdrant_point_id`` linking it to its
embedding, so retrieval results always resolve back to a citable, versioned document.
"""

from __future__ import annotations

import uuid

from athlord_persistence import TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from rag_evidence.infrastructure.db.base import Base


class Document(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A source document in the scientific corpus (paper, textbook chapter, guideline).

    A uniqueness constraint on ``(source, external_id)`` makes ingestion idempotent: re-fetching
    the same document from the same provider updates rather than duplicates it.

    Attributes:
        source: Provider the document came from (``"pubmed"``, ``"openalex"``, ``"crossref"``,
            ``"textbook"``, ...).
        external_id: The provider's identifier for the document.
        doi: Digital Object Identifier, when available.
        title: Document title.
        authors: Ordered author list as JSON.
        year: Publication year.
        discipline: Primary scientific discipline (aligns with the agent domains).
        quality_tier: Evidence-quality tier (``"peer_reviewed"``, ``"textbook"``,
            ``"preprint"``, ``"grey"``) used to rank/filter citations.
        url: Canonical URL.
        abstract: Abstract or summary text.
        chunks: The embedded chunks derived from this document.
    """

    __tablename__ = "documents"
    __table_args__ = (
        UniqueConstraint("source", "external_id", name="uq_documents_source_external_id"),
    )

    source: Mapped[str] = mapped_column(String(32), nullable=False)
    external_id: Mapped[str] = mapped_column(String(256), nullable=False)
    doi: Mapped[str | None] = mapped_column(String(256), nullable=True, index=True)
    title: Mapped[str] = mapped_column(Text, nullable=False, default="")
    authors: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    discipline: Mapped[str] = mapped_column(String(48), nullable=False, default="", index=True)
    quality_tier: Mapped[str] = mapped_column(
        String(32), nullable=False, default="peer_reviewed", index=True
    )
    url: Mapped[str] = mapped_column(String(1024), nullable=False, default="")
    abstract: Mapped[str] = mapped_column(Text, nullable=False, default="")

    chunks: Mapped[list[Chunk]] = relationship(
        back_populates="document", cascade="all, delete-orphan"
    )


class Chunk(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A retrievable text chunk of a document, linked to its Qdrant embedding.

    Attributes:
        document_id: Parent document.
        ordinal: Zero-based position of the chunk within the document.
        text: The chunk's text content (returned verbatim as a citation quote).
        token_count: Token length of ``text`` (for context-budget accounting).
        embedding_model: Identifier of the model that produced the embedding (corpus is
            re-embedded when this changes).
        qdrant_point_id: The point id of this chunk's vector in Qdrant.
        document: The parent document.
    """

    __tablename__ = "chunks"
    __table_args__ = (
        UniqueConstraint("qdrant_point_id", name="uq_chunks_qdrant_point_id"),
        UniqueConstraint("document_id", "ordinal", name="uq_chunks_document_id_ordinal"),
    )

    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    ordinal: Mapped[int] = mapped_column(Integer, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    token_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    embedding_model: Mapped[str] = mapped_column(String(128), nullable=False, default="")
    qdrant_point_id: Mapped[uuid.UUID] = mapped_column(nullable=False, default=uuid.uuid4)

    document: Mapped[Document] = relationship(back_populates="chunks")
