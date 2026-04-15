from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

ExtractionProviderName = Literal["ollama", "openai", "anthropic"]

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[3] / ".data" / "extraction-config.json"


class ExtractionConfig(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    provider: ExtractionProviderName = "ollama"
    model: str = "qwen2.5:32b"
    base_url: str = Field(
        default="http://host.docker.internal:11434",
        validation_alias="baseUrl",
        serialization_alias="baseUrl",
    )
    api_key_env: str | None = Field(
        default=None,
        validation_alias="apiKeyEnv",
        serialization_alias="apiKeyEnv",
    )
    allow_paid_provider: bool = Field(
        default=False,
        validation_alias="allowPaidProvider",
        serialization_alias="allowPaidProvider",
    )

    @model_validator(mode="after")
    def validate_provider_safety(self) -> "ExtractionConfig":
        if self.provider in {"openai", "anthropic"} and not self.allow_paid_provider:
            raise ValueError(
                "Paid providers require allowPaidProvider=true before the extraction runtime can use them."
            )
        return self


def load_extraction_config(path: Path | None = None) -> ExtractionConfig:
    config_path = path or DEFAULT_CONFIG_PATH
    if not config_path.exists():
        return ExtractionConfig()

    payload = json.loads(config_path.read_text(encoding="utf-8"))
    return ExtractionConfig.model_validate(payload)
