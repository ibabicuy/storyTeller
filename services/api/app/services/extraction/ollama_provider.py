from __future__ import annotations

import json
from urllib import error, request

from app.services.extraction.base import ExtractionError
from app.services.extraction.config import ExtractionConfig


def _build_prompt(story_text: str) -> str:
    return (
        "Extract narrative records from the story text and return strict JSON "
        'with shape {"records":[...]} using only record_type values '
        '"character", "event", "location", or "organization". '
        "Each record needs canonical_name, optional summary, optional attributes object, "
        "and optional evidence array with excerpt_text and relationship_type.\n\n"
        f"Story:\n{story_text}"
    )


class OllamaExtractionProvider:
    @property
    def provider_name(self) -> str:
        return "ollama"

    def extract(self, *, story_text: str, config: ExtractionConfig) -> dict[str, object]:
        payload = json.dumps(
            {
                "model": config.model,
                "prompt": _build_prompt(story_text),
                "stream": False,
                "format": "json",
            }
        ).encode("utf-8")
        endpoint = f"{config.base_url.rstrip('/')}/api/generate"
        http_request = request.Request(
            endpoint,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with request.urlopen(http_request, timeout=300) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (error.URLError, TimeoutError, OSError) as exc:
            raise ExtractionError("Extraction failed because the Ollama provider could not be reached.") from exc
        except json.JSONDecodeError as exc:
            raise ExtractionError("Extraction failed because the Ollama response was not valid JSON.") from exc

        raw_response = body.get("response")
        if not isinstance(raw_response, str):
            raise ExtractionError("Extraction failed because the Ollama response body was missing JSON content.")

        try:
            parsed = json.loads(raw_response)
        except json.JSONDecodeError as exc:
            raise ExtractionError("Extraction failed because the Ollama response payload was malformed.") from exc

        if not isinstance(parsed, dict):
            raise ExtractionError("Extraction failed because the Ollama response payload was not an object.")
        return parsed
