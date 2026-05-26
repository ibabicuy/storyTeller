from __future__ import annotations

import pytest


# CONV-06: graceful ignorance phrase when no context available
@pytest.mark.xfail(reason="CONV-06: not yet implemented", strict=True)
def test_graceful_ignorance_phrase() -> None:
    """build_messages() with empty context_chunks includes graceful ignorance phrase in system message."""
    try:
        from app.services.conversation.prompt import build_messages
    except ImportError:
        pytest.skip("module not yet implemented")

    messages = build_messages(
        character_name="Gandalf",
        character_summary="A wizard of great power.",
        context_chunks=[],
        conversation_history=[],
    )

    assert isinstance(messages, list), "build_messages() must return a list"
    assert len(messages) > 0, "build_messages() must return at least one message"

    # Find the system message
    system_messages = [m for m in messages if m.get("role") == "system"]
    assert len(system_messages) > 0, "build_messages() must include a system message"

    system_content = system_messages[0].get("content", "").lower()

    # The system message must contain a graceful ignorance phrase
    graceful_phrases = ["don't know", "do not know", "beyond my knowledge", "no knowledge"]
    assert any(phrase in system_content for phrase in graceful_phrases), (
        f"System message must contain a graceful ignorance phrase "
        f"(one of {graceful_phrases!r}) when context_chunks is empty. "
        f"Got: {system_content!r}"
    )
