from __future__ import annotations

from app.services.indexing.config import EmbeddingConfig


class OllamaEmbeddingProvider:
    @property
    def provider_name(self) -> str:
        return "ollama"

    def get_llama_embed_model(self, config: EmbeddingConfig):
        from llama_index.embeddings.ollama import OllamaEmbedding

        return OllamaEmbedding(
            model_name=config.model,
            base_url=config.base_url,
        )
