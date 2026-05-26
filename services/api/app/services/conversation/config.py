from __future__ import annotations

import os
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

ConversationProviderName = Literal["ollama", "openai"]


class ConversationConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    provider: ConversationProviderName = "ollama"
    model: str = "llama3.2"
    base_url: str = Field(
        default="http://ollama:11434",
        validation_alias="baseUrl",
        serialization_alias="baseUrl",
    )
    num_ctx: int = 4096
    allow_paid_provider: bool = Field(
        default=False,
        validation_alias="allowPaidProvider",
        serialization_alias="allowPaidProvider",
    )

    @model_validator(mode="after")
    def validate_provider_safety(self) -> "ConversationConfig":
        if self.provider == "openai" and not self.allow_paid_provider:
            raise ValueError(
                "Paid providers require allowPaidProvider=true before the conversation runtime can use them."
            )
        return self


def load_conversation_config() -> ConversationConfig:
    provider = os.getenv("STORYTELLER_CONVERSATION_PROVIDER", "ollama")
    allow_paid = provider == "openai"
    return ConversationConfig(
        provider=provider,
        model=os.getenv("STORYTELLER_CONVERSATION_MODEL", "llama3.2"),
        **{"baseUrl": os.getenv("STORYTELLER_CONVERSATION_BASE_URL", "http://ollama:11434")},
        **{"allowPaidProvider": allow_paid},
    )
