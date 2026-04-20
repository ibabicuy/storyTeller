from __future__ import annotations

from typing import Protocol

from app.services.indexing.config import EmbeddingConfig


class EmbeddingError(RuntimeError):
    pass


class EmbeddingProvider(Protocol):
    @property
    def provider_name(self) -> str: ...


def get_embedding_provider(config: EmbeddingConfig) -> "EmbeddingProvider":
    if config.provider == "ollama":
        from app.services.indexing.ollama_provider import OllamaEmbeddingProvider

        return OllamaEmbeddingProvider()
    if config.provider == "openai":
        from app.services.indexing.openai_provider import OpenAIEmbeddingProvider

        return OpenAIEmbeddingProvider()
    raise EmbeddingError(
        f"Embedding provider '{config.provider}' is configured but not implemented."
    )
