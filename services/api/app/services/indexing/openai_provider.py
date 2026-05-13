from __future__ import annotations

import os

from app.services.indexing.base import EmbeddingError
from app.services.indexing.config import EmbeddingConfig


class OpenAIEmbeddingProvider:
    @property
    def provider_name(self) -> str:
        return "openai"

    def get_llama_embed_model(self, config: EmbeddingConfig):
        if not os.environ.get("OPENAI_API_KEY"):
            raise EmbeddingError(
                "OpenAI embedding provider requires OPENAI_API_KEY environment variable."
            )
        from llama_index.embeddings.openai import OpenAIEmbedding

        return OpenAIEmbedding(model=config.model)
