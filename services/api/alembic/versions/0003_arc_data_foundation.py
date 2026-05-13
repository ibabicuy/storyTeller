"""arc data foundation: add story_arc, story_arc_event tables and chronological_order to narrative_record.

Revision ID: 0003_arc_data_foundation
Revises: 0002_story_indexing
Create Date: 2026-05-07
"""
from __future__ import annotations

import sqlalchemy as sa
import sqlalchemy.dialects.postgresql as pg
from alembic import op

revision = "0003_arc_data_foundation"
down_revision = "0002_story_indexing"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Add chronological_order to narrative_record
    op.add_column(
        "narrative_record",
        sa.Column("chronological_order", sa.Integer(), nullable=True),
    )
    op.create_index(
        "ix_narrative_record_chronological_order",
        "narrative_record",
        ["chronological_order"],
    )

    # 2. Create story_arc table
    op.create_table(
        "story_arc",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "project_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("origin", sa.Text(), nullable=False, server_default="extracted"),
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
        sa.CheckConstraint(
            "origin in ('extracted', 'manual')",
            name="ck_story_arc_origin",
        ),
    )
    op.create_index("ix_story_arc_project_id", "story_arc", ["project_id"])

    # 3. Create story_arc_event join table
    op.create_table(
        "story_arc_event",
        sa.Column(
            "arc_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("story_arc.id", ondelete="CASCADE"),
            primary_key=True,
            nullable=False,
        ),
        sa.Column(
            "event_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("narrative_record.id", ondelete="CASCADE"),
            primary_key=True,
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_table("story_arc_event")
    op.drop_index("ix_story_arc_project_id", table_name="story_arc")
    op.drop_table("story_arc")
    op.drop_index(
        "ix_narrative_record_chronological_order",
        table_name="narrative_record",
    )
    op.drop_column("narrative_record", "chronological_order")
