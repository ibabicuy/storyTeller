"""story indexing: enable pgvector extension, add 'indexing' processing stage,
and add embedding_provider/embedding_dimensions to project_revision for D-10.

Revision ID: 0002_story_indexing
Revises: 0001_canonical_story_foundation
Create Date: 2026-04-20
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0002_story_indexing"
down_revision = "0002_manual_curation_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pgvector extension (requires pgvector/pgvector:pg18 image)
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # Update ProcessingRun stage CHECK constraint to include 'indexing'
    # New pipeline order: queued -> normalizing -> indexing -> extracting -> completed | failed
    op.execute("ALTER TABLE processing_run DROP CONSTRAINT ck_processing_run_stage")
    op.execute(
        "ALTER TABLE processing_run ADD CONSTRAINT ck_processing_run_stage "
        "CHECK (stage in ('queued', 'normalizing', 'indexing', 'extracting', 'completed', 'failed'))"
    )

    # Add embedding provider/dimensions columns to project_revision for D-10:
    # hard-fail cross-revision provider mismatch detection.
    # Nullable: set AFTER indexing succeeds; NULL means "not yet indexed".
    op.add_column(
        "project_revision",
        sa.Column("embedding_provider", sa.String(), nullable=True),
    )
    op.add_column(
        "project_revision",
        sa.Column("embedding_dimensions", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("project_revision", "embedding_dimensions")
    op.drop_column("project_revision", "embedding_provider")

    op.execute("ALTER TABLE processing_run DROP CONSTRAINT ck_processing_run_stage")
    op.execute(
        "ALTER TABLE processing_run ADD CONSTRAINT ck_processing_run_stage "
        "CHECK (stage in ('queued', 'normalizing', 'extracting', 'completed', 'failed'))"
    )
    op.execute("DROP EXTENSION IF EXISTS vector")
