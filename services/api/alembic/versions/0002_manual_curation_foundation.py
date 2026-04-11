"""manual curation foundation

Revision ID: 0002_manual_curation_foundation
Revises: 0001_canonical_story_foundation
Create Date: 2026-04-11 19:30:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0002_manual_curation_foundation"
down_revision = "0001_canonical_story_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "curated_record",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_record_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("record_type", sa.Text(), nullable=False),
        sa.Column("canonical_name", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column(
            "attributes_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column("status", sa.Text(), nullable=False, server_default=sa.text("'active'")),
        sa.Column("merged_into_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint("status in ('active', 'merged')", name="ck_curated_record_status"),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_record_id"], ["narrative_record.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["merged_into_id"], ["curated_record.id"], ondelete="SET NULL"),
        sa.UniqueConstraint("source_record_id", "status", name="uq_curated_record_source_record_status"),
    )
    op.create_index("ix_curated_record_project_id", "curated_record", ["project_id"], unique=False)
    op.create_index("ix_curated_record_source_record_id", "curated_record", ["source_record_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_curated_record_source_record_id", table_name="curated_record")
    op.drop_index("ix_curated_record_project_id", table_name="curated_record")
    op.drop_table("curated_record")
