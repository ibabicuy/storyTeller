"""canonical story foundation

Revision ID: 0001_canonical_story_foundation
Revises:
Create Date: 2026-04-09 18:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0001_canonical_story_foundation"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "project",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("overview_route", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_project_updated_at", "project", ["updated_at"], unique=False)

    op.create_table(
        "source_document",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_kind", sa.Text(), nullable=False),
        sa.Column("source_status", sa.Text(), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("story_text", sa.Text(), nullable=True),
        sa.Column("original_filename", sa.Text(), nullable=True),
        sa.Column("mime_type", sa.Text(), nullable=True),
        sa.Column("byte_size", sa.BigInteger(), nullable=True),
        sa.Column("stored_path", sa.Text(), nullable=True),
        sa.Column("storage_provider", sa.Text(), nullable=True),
        sa.Column("checksum_sha256", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint(
            "source_kind in ('pasted_text', 'uploaded_file')",
            name="ck_source_document_source_kind",
        ),
        sa.CheckConstraint(
            "source_status in ('draft', 'saved')",
            name="ck_source_document_source_status",
        ),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_source_document_project_id", "source_document", ["project_id"], unique=False)
    op.create_index("ix_source_document_stored_path", "source_document", ["stored_path"], unique=False)

    op.create_table(
        "project_revision",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("revision_number", sa.Integer(), nullable=False),
        sa.Column("change_summary", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("project_id", "revision_number", name="uq_project_revision_project_revision_number"),
    )
    op.create_index("ix_project_revision_project_id", "project_revision", ["project_id"], unique=False)

    op.create_table(
        "narrative_record",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("project_revision_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("record_type", sa.Text(), nullable=False),
        sa.Column("canonical_name", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("attributes_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_revision_id"], ["project_revision.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_narrative_record_project_id", "narrative_record", ["project_id"], unique=False)
    op.create_index("ix_narrative_record_record_type", "narrative_record", ["record_type"], unique=False)

    op.create_table(
        "source_span",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("source_document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("start_offset", sa.Integer(), nullable=False),
        sa.Column("end_offset", sa.Integer(), nullable=False),
        sa.Column("excerpt_text", sa.Text(), nullable=False),
        sa.Column("chapter_label", sa.Text(), nullable=True),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("bounding_box_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("start_offset >= 0", name="ck_source_span_start_offset_non_negative"),
        sa.CheckConstraint("end_offset > start_offset", name="ck_source_span_end_offset_gt_start_offset"),
        sa.ForeignKeyConstraint(["source_document_id"], ["source_document.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_source_span_source_document_id", "source_span", ["source_document_id"], unique=False)

    op.create_table(
        "evidence_link",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("narrative_record_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_span_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("relationship_type", sa.Text(), nullable=False, server_default=sa.text("'supports'")),
        sa.Column("confidence", sa.Numeric(5, 4), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint(
            "relationship_type in ('supports', 'contradicts', 'mentions')",
            name="ck_evidence_link_relationship_type",
        ),
        sa.ForeignKeyConstraint(["narrative_record_id"], ["narrative_record.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_span_id"], ["source_span.id"], ondelete="CASCADE"),
        sa.UniqueConstraint(
            "narrative_record_id",
            "source_span_id",
            "relationship_type",
            name="uq_evidence_link_record_span_relationship",
        ),
    )
    op.create_index("ix_evidence_link_narrative_record_id", "evidence_link", ["narrative_record_id"], unique=False)
    op.create_index("ix_evidence_link_source_span_id", "evidence_link", ["source_span_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_evidence_link_source_span_id", table_name="evidence_link")
    op.drop_index("ix_evidence_link_narrative_record_id", table_name="evidence_link")
    op.drop_table("evidence_link")

    op.drop_index("ix_source_span_source_document_id", table_name="source_span")
    op.drop_table("source_span")

    op.drop_index("ix_narrative_record_record_type", table_name="narrative_record")
    op.drop_index("ix_narrative_record_project_id", table_name="narrative_record")
    op.drop_table("narrative_record")

    op.drop_index("ix_project_revision_project_id", table_name="project_revision")
    op.drop_table("project_revision")

    op.drop_index("ix_source_document_stored_path", table_name="source_document")
    op.drop_index("ix_source_document_project_id", table_name="source_document")
    op.drop_table("source_document")

    op.drop_index("ix_project_updated_at", table_name="project")
    op.drop_table("project")
