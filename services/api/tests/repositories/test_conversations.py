from __future__ import annotations

import pytest

from app.db.session import reset_all_tables


def setup_function() -> None:
    reset_all_tables()


# CONV-04: chronological boundary stored at session creation
def test_session_boundary_stored() -> None:
    """create_session() stores chronological_boundary; get_session_with_messages() returns it."""
    try:
        from app.repositories.conversations import create_session, get_session_with_messages
    except ImportError:
        pytest.skip("module not yet implemented")

    from app.db.session import get_db_session

    session = get_db_session()
    try:
        conv_session = create_session(
            session,
            project_id="00000000-0000-0000-0000-000000000001",
            character_record_id="00000000-0000-0000-0000-000000000002",
            chronological_boundary=42,
        )
        session_id = conv_session.id

        retrieved = get_session_with_messages(session, session_id=session_id)
        assert retrieved is not None
        assert retrieved.chronological_boundary == 42
    finally:
        session.close()
