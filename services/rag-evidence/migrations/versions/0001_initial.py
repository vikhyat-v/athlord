"""Initial RAG corpus-catalog schema: documents + chunks.

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-11
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SCHEMA = "rag"


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    ]


def upgrade() -> None:
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")

    op.create_table(
        "documents",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("external_id", sa.String(length=256), nullable=False),
        sa.Column("doi", sa.String(length=256), nullable=True),
        sa.Column("title", sa.Text(), nullable=False, server_default=""),
        sa.Column(
            "authors", postgresql.JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")
        ),
        sa.Column("year", sa.Integer(), nullable=True),
        sa.Column("discipline", sa.String(length=48), nullable=False, server_default=""),
        sa.Column(
            "quality_tier",
            sa.String(length=32),
            nullable=False,
            server_default="peer_reviewed",
        ),
        sa.Column("url", sa.String(length=1024), nullable=False, server_default=""),
        sa.Column("abstract", sa.Text(), nullable=False, server_default=""),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_documents"),
        sa.UniqueConstraint("source", "external_id", name="uq_documents_source_external_id"),
        schema=SCHEMA,
    )
    op.create_index("ix_documents_doi", "documents", ["doi"], schema=SCHEMA)
    op.create_index("ix_documents_year", "documents", ["year"], schema=SCHEMA)
    op.create_index("ix_documents_discipline", "documents", ["discipline"], schema=SCHEMA)
    op.create_index("ix_documents_quality_tier", "documents", ["quality_tier"], schema=SCHEMA)

    op.create_table(
        "chunks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("token_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("embedding_model", sa.String(length=128), nullable=False, server_default=""),
        sa.Column("qdrant_point_id", sa.Uuid(), nullable=False),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_chunks"),
        sa.ForeignKeyConstraint(
            ["document_id"],
            [f"{SCHEMA}.documents.id"],
            name="fk_chunks_document_id_documents",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("qdrant_point_id", name="uq_chunks_qdrant_point_id"),
        sa.UniqueConstraint("document_id", "ordinal", name="uq_chunks_document_id_ordinal"),
        schema=SCHEMA,
    )
    op.create_index("ix_chunks_document_id", "chunks", ["document_id"], schema=SCHEMA)


def downgrade() -> None:
    op.drop_table("chunks", schema=SCHEMA)
    op.drop_table("documents", schema=SCHEMA)
    # Schema retained: the Alembic version table lives in it.
