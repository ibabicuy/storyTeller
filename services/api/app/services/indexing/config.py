from __future__ import annotations

import os
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

EmbeddingProviderName = Literal["ollama", "openai"]


class EmbeddingConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    provider: EmbeddingProviderName = "ollama"
    model: str = "nomic-embed-text"
    base_url: str = Field(
        default="http://ollama:11434",
        validation_alias="baseUrl",
        serialization_alias="baseUrl",
    )
    dimensions: int = 768
    chunk_size: int = 512
    chunk_overlap: int = 64
    allow_paid_provider: bool = Field(
        default=False,
        validation_alias="allowPaidProvider",
        serialization_alias="allowPaidProvider",
    )

    @model_validator(mode="after")
    def validate_provider_safety(self) -> "EmbeddingConfig":
        if self.provider == "openai" and not self.allow_paid_provider:
            raise ValueError(
                "Paid providers require allowPaidProvider=true before the embedding runtime can use them."
            )
        if self.provider == "openai" and self.dimensions == 768:
            # Auto-correct dimensions for OpenAI models (text-embedding-3-small / text-embedding-ada-002 = 1536)
            object.__setattr__(self, "dimensions", 1536)
        return self


def load_embedding_config() -> EmbeddingConfig:
    provider = os.getenv("STORYTELLER_EMBEDDING_PROVIDER", "ollama")
    allow_paid = provider == "openai"  # OpenAI requires explicit opt-in via env
    return EmbeddingConfig(
        provider=provider,
        model=os.getenv("STORYTELLER_EMBEDDING_MODEL", "nomic-embed-text"),
        **{"baseUrl": os.getenv("STORYTELLER_EMBEDDING_BASE_URL", "http://ollama:11434")},
        chunk_size=int(os.getenv("STORYTELLER_CHUNK_SIZE", "512")),
        chunk_overlap=int(os.getenv("STORYTELLER_CHUNK_OVERLAP", "64")),
        **{"allowPaidProvider": allow_paid},
    )
