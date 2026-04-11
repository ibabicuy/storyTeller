from __future__ import annotations

from pydantic import ValidationError

from app.services.extraction.base import ExtractionError, ExtractionProvider, get_extraction_provider
from app.services.extraction.config import ExtractionConfig, load_extraction_config
from app.services.extraction.types import ExtractionEnvelope


def extract_narrative_records(
    *,
    story_text: str,
    provider: ExtractionProvider | None = None,
    config: ExtractionConfig | None = None,
) -> ExtractionEnvelope:
    resolved_config = config or load_extraction_config()
    resolved_provider = provider or get_extraction_provider(resolved_config)
    try:
        payload = resolved_provider.extract(story_text=story_text, config=resolved_config)
        return ExtractionEnvelope.model_validate(payload)
    except ExtractionError:
        raise
    except ValidationError as exc:
        raise ExtractionError("Extraction failed while parsing provider output.") from exc
    except Exception as exc:
        raise ExtractionError("Extraction failed while generating reviewable narrative records.") from exc
