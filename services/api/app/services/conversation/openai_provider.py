from __future__ import annotations

from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.services.conversation.config import ConversationConfig


class OpenAIConversationProvider:
    @property
    def provider_name(self) -> str:
        return "openai"

    async def stream_chat(
        self,
        messages: list[dict],
        config: "ConversationConfig",
    ) -> AsyncIterator[str]:
        import openai

        # Use config base_url if it differs from the Ollama default
        base_url = config.base_url if config.base_url != "http://ollama:11434" else None
        client = openai.AsyncOpenAI(base_url=base_url)
        stream = await client.chat.completions.create(
            model=config.model,
            messages=messages,
            stream=True,
        )
        async for chunk in stream:
            delta = (
                chunk.choices[0].delta.content
                if chunk.choices and chunk.choices[0].delta.content
                else ""
            )
            if delta:
                yield delta
