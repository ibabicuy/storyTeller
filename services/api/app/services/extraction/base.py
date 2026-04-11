from __future__ import annotations

from typing import Protocol

from app.services.extraction.config import ExtractionConfig


class ExtractionError(RuntimeError):
    pass


class ExtractionProvider(Protocol):
    @property
    def provider_name(self) -> str: ...

    def extract(self, *, story_text: str, config: ExtractionConfig) -> dict[str, object]: ...


def get_extraction_provider(config: ExtractionConfig) -> ExtractionProvider:
    if config.provider == "ollama":
        from app.services.extraction.ollama_provider import OllamaExtractionProvider

        return OllamaExtractionProvider()

    raise ExtractionError(f"Extraction provider '{config.provider}' is configured but not implemented.")
