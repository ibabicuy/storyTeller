"""conversation tables: add conversation_session and conversation_message tables.

Revision ID: 0004_conversation_tables
Revises: 0003_arc_data_foundation
Create Date: 2026-05-26
"""
from __future__ import annotations

import sqlalchemy as sa
import sqlalchemy.dialects.postgresql as pg
from alembic import op

revision = "0004_conversation_tables"
down_revision = "0003_arc_data_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Create conversation_session table (parent)
    op.create_table(
        "conversation_session",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "project_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "character_record_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("curated_record.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("chronological_boundary", sa.Integer(), nullable=False),
        sa.Column("title", sa.Text(), nullable=True),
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
    )
    op.create_index(
        "ix_conversation_session_project_id",
        "conversation_session",
        ["project_id"],
    )
    op.create_index(
        "ix_conversation_session_character_record_id",
        "conversation_session",
        ["character_record_id"],
    )

    # 2. Create conversation_message table (child)
    op.create_table(
        "conversation_message",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "session_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("conversation_session.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "role in ('user', 'assistant')",
            name="ck_conversation_message_role",
        ),
    )
    op.create_index(
        "ix_conversation_message_session_id",
        "conversation_message",
        ["session_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_conversation_message_session_id", table_name="conversation_message")
    op.drop_table("conversation_message")
    op.drop_index(
        "ix_conversation_session_character_record_id",
        table_name="conversation_session",
    )
    op.drop_index(
        "ix_conversation_session_project_id",
        table_name="conversation_session",
    )
    op.drop_table("conversation_session")
