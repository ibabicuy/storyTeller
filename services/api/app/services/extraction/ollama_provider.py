from __future__ import annotations

import json
from urllib import error, request

from app.services.extraction.base import ExtractionError
from app.services.extraction.config import ExtractionConfig


_SCHEMA_EXAMPLE = """\
{
  "records": [
    {
      "record_type": "character",
      "canonical_name": "Frodo Baggins",
      "summary": "A hobbit who carries the One Ring to Mount Doom.",
      "attributes": {
        "aliases": ["Mr. Underhill"],
        "roles": ["Ring-bearer"],
        "relationships": [
          {"targetName": "Samwise Gamgee", "relationshipType": "companion", "summary": "Loyal friend and gardener"}
        ]
      },
      "evidence": [
        {"excerpt_text": "Frodo felt the weight of the Ring around his neck.", "relationship_type": "supports"}
      ]
    },
    {
      "record_type": "event",
      "canonical_name": "Council of Elrond",
      "summary": "A council held to decide the fate of the One Ring.",
      "attributes": {},
      "evidence": [
        {"excerpt_text": "The council gathered in the House of Elrond.", "relationship_type": "supports"}
      ]
    }
  ]
}"""


def _build_prompt(story_text: str) -> str:
    return (
        "You are a narrative extraction engine. Read the story text below and extract "
        "all narrative records. Return ONLY valid JSON matching this exact schema.\n\n"
        "RULES:\n"
        '- The root object MUST have a single key "records" containing an array.\n'
        '- Each record MUST have "record_type" (one of: "character", "event", "location", "organization") '
        'and "canonical_name" (string).\n'
        '- Each record MAY have "summary" (string or null), "attributes" (object, default {}), '
        'and "evidence" (array, default []).\n'
        "- For characters, attributes SHOULD include: "
        '"aliases" (string array), "roles" (string array), '
        '"relationships" (array of {targetName, relationshipType, summary}).\n'
        '- Each evidence item MUST have "excerpt_text" (string) and '
        '"relationship_type" (one of: "supports", "contradicts", "mentions", default "supports").\n'
        "- Do NOT include any keys not listed above. Do NOT wrap in markdown code fences.\n"
        "- Output ONLY the JSON object, nothing else.\n\n"
        f"EXAMPLE OUTPUT:\n{_SCHEMA_EXAMPLE}\n\n"
        f"STORY TEXT:\n{story_text}"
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
        except error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", errors="replace")[:500]
            except Exception:  # pragma: no cover - best effort
                pass
            raise ExtractionError(
                f"Extraction failed because the Ollama provider returned HTTP {exc.code} for model "
                f"'{config.model}'. {detail}".rstrip()
            ) from exc
        except error.URLError as exc:
            raise ExtractionError(
                f"Extraction failed because the Ollama provider could not be reached at {config.base_url}."
            ) from exc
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
