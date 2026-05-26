from __future__ import annotations

from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

import ollama

if TYPE_CHECKING:
    from app.services.conversation.config import ConversationConfig


class OllamaConversationProvider:
    @property
    def provider_name(self) -> str:
        return "ollama"

    async def stream_chat(
        self,
        messages: list[dict],
        config: "ConversationConfig",
    ) -> AsyncIterator[str]:
        client = ollama.AsyncClient(host=config.base_url)
        async for chunk in await client.chat(
            model=config.model,
            messages=messages,
            stream=True,
            options=ollama.Options(num_ctx=config.num_ctx),
        ):
            token = chunk.message.content
            if token:
                yield token
