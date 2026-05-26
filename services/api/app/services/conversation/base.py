from __future__ import annotations

from collections.abc import AsyncIterator
from typing import TYPE_CHECKING, Protocol

from app.services.conversation.config import ConversationConfig

if TYPE_CHECKING:
    pass


class ConversationError(RuntimeError):
    pass


class ConversationProvider(Protocol):
    @property
    def provider_name(self) -> str: ...

    async def stream_chat(
        self,
        messages: list[dict],
        config: ConversationConfig,
    ) -> AsyncIterator[str]: ...


def get_conversation_provider(config: ConversationConfig) -> "ConversationProvider":
    if config.provider == "ollama":
        from app.services.conversation.ollama_provider import OllamaConversationProvider

        return OllamaConversationProvider()
    if config.provider == "openai":
        from app.services.conversation.openai_provider import OpenAIConversationProvider

        return OpenAIConversationProvider()
    raise ConversationError(
        f"Conversation provider '{config.provider}' is configured but not implemented."
    )
