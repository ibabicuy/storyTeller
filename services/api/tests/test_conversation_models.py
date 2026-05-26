"""Tests for ConversationSession and ConversationMessage ORM models (Task 1 TDD — RED phase).

These tests verify that the models are importable, have the correct tablenames,
required columns, foreign key constraints, and CheckConstraint on role.
"""
from __future__ import annotations

from sqlalchemy import CheckConstraint


def test_conversation_session_importable() -> None:
    """ConversationSession is importable from app.db.models without error."""
    from app.db.models import ConversationSession  # noqa: F401


def test_conversation_message_importable() -> None:
    """ConversationMessage is importable from app.db.models without error."""
    from app.db.models import ConversationMessage  # noqa: F401


def test_conversation_session_tablename() -> None:
    """ConversationSession.__tablename__ == 'conversation_session'."""
    from app.db.models import ConversationSession

    assert ConversationSession.__tablename__ == "conversation_session"


def test_conversation_message_tablename() -> None:
    """ConversationMessage.__tablename__ == 'conversation_message'."""
    from app.db.models import ConversationMessage

    assert ConversationMessage.__tablename__ == "conversation_message"


def test_conversation_session_has_required_columns() -> None:
    """ConversationSession has id, project_id, character_record_id, chronological_boundary, title columns."""
    from app.db.models import ConversationSession

    mapper = ConversationSession.__mapper__
    column_names = {c.key for c in mapper.columns}
    assert "id" in column_names
    assert "project_id" in column_names
    assert "character_record_id" in column_names
    assert "chronological_boundary" in column_names
    assert "title" in column_names


def test_conversation_session_chronological_boundary_not_nullable() -> None:
    """ConversationSession.chronological_boundary is NOT NULL (Integer, nullable=False)."""
    from app.db.models import ConversationSession

    col = ConversationSession.__mapper__.columns["chronological_boundary"]
    assert not col.nullable, "chronological_boundary must be nullable=False"


def test_conversation_session_character_record_id_fk_references_curated_record() -> None:
    """ConversationSession.character_record_id FK references curated_record.id."""
    from app.db.models import ConversationSession

    col = ConversationSession.__mapper__.columns["character_record_id"]
    fk_targets = {fk.target_fullname for fk in col.foreign_keys}
    assert "curated_record.id" in fk_targets, (
        f"character_record_id FK must reference curated_record.id, got: {fk_targets}"
    )


def test_conversation_message_has_role_check_constraint() -> None:
    """ConversationMessage.__table_args__ contains CheckConstraint for role in ('user', 'assistant')."""
    from app.db.models import ConversationMessage

    table_args = ConversationMessage.__table_args__
    constraints = [a for a in table_args if isinstance(a, CheckConstraint)]
    assert any("role" in str(c.sqltext) for c in constraints), (
        "ConversationMessage must have a CheckConstraint on role"
    )
    role_constraint = next(c for c in constraints if "role" in str(c.sqltext))
    assert "user" in str(role_constraint.sqltext)
    assert "assistant" in str(role_constraint.sqltext)


def test_conversation_message_session_relationship_back_populates() -> None:
    """ConversationMessage.session relationship uses back_populates='messages'."""
    from app.db.models import ConversationMessage

    rel = ConversationMessage.__mapper__.relationships["session"]
    assert rel.back_populates == "messages"


def test_project_has_conversation_sessions_relationship() -> None:
    """Project model has a conversation_sessions relationship."""
    from app.db.models import Project

    relationship_names = {r.key for r in Project.__mapper__.relationships}
    assert "conversation_sessions" in relationship_names, (
        "Project must have a conversation_sessions relationship"
    )
