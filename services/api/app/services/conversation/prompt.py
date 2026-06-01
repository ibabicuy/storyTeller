from __future__ import annotations

from typing import TYPE_CHECKING

import tiktoken

if TYPE_CHECKING:
    from app.db.models import ConversationMessage, ConversationSession

_enc = tiktoken.get_encoding("cl100k_base")

SYSTEM_PROMPT_TEMPLATE = (
    "You are {character_name}. {character_summary}\n\n"
    "Stay in character at all times. Speak as {character_name} would speak.\n"
    "You only know what you have personally experienced up to this point in the story.\n"
    "If asked about something you have no knowledge of, say so in character — use phrases "
    'like "I\'m afraid I don\'t know of such a thing" or "That is beyond my knowledge" rather\n'
    "than confabulating or breaking character. Never acknowledge being an AI or a fictional character.\n\n"
    "{context_section}"
)

EMPTY_CONTEXT_NOTE = (
    "You have no specific recollections relevant to this topic. "
    "Respond with an in-character acknowledgement of ignorance."
)


def _count_tokens(text: str) -> int:
    return len(_enc.encode(text))


def build_history_within_budget(
    messages: list["ConversationMessage"],
    budget: int = 4096,
) -> list[dict]:
    """Return most-recent messages that fit within token budget. Oldest trimmed first."""
    result: list[dict] = []
    used = 0
    for msg in reversed(messages):
        tokens = _count_tokens(msg.content) + 4  # ~4 overhead per message
        if used + tokens > budget:
            break
        result.append({"role": msg.role, "content": msg.content})
        used += tokens
    return list(reversed(result))


def build_messages(
    session: "ConversationSession | None" = None,
    context_chunks: list[str] | None = None,
    user_content: str = "",
    *,
    character_name: str | None = None,
    character_summary: str = "",
    conversation_history: list | None = None,
) -> list[dict]:
    """Assemble LLM messages list from session context, retrieval chunks, and user input.

    Supports two calling conventions:
    - Production: build_messages(session, context_chunks, user_content)
      where session has session.character.canonical_name and session.messages
    - Test / standalone: build_messages(character_name=..., character_summary=...,
      context_chunks=..., conversation_history=...)
    """
    if context_chunks is None:
        context_chunks = []

    # Resolve character identity.
    # session.character may be None when character_record_id does not resolve
    # to a CuratedRecord (e.g. early-development test fixtures with synthetic
    # UUIDs). Fall back to provided/default identity in that case.
    if session is not None and session.character is not None:
        resolved_name = session.character.canonical_name
        resolved_summary = getattr(session.character, "summary", "") or ""
    else:
        resolved_name = character_name or "Unknown"
        resolved_summary = character_summary

    # Build context section
    if context_chunks:
        context_section = "\n\nRelevant knowledge:\n" + "\n---\n".join(context_chunks)
    else:
        context_section = EMPTY_CONTEXT_NOTE

    system_text = SYSTEM_PROMPT_TEMPLATE.format(
        character_name=resolved_name,
        character_summary=resolved_summary,
        context_section=context_section,
    )

    # Build history
    if session is not None:
        history = build_history_within_budget(session.messages)
    elif conversation_history is not None:
        # Accept plain dicts directly (test mode)
        history = list(conversation_history)
    else:
        history = []

    # Add user turn if provided
    user_turn: list[dict] = []
    if user_content:
        user_turn = [{"role": "user", "content": user_content}]

    return [{"role": "system", "content": system_text}] + history + user_turn
