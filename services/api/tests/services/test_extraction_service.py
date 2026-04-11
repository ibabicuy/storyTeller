from __future__ import annotations

from app.services.extraction.base import ExtractionProvider
from app.services.extraction.config import ExtractionConfig
from app.services.extraction.service import extract_narrative_records
from app.services.extraction.types import ExtractionEnvelope


class StubExtractionProvider(ExtractionProvider):
    def __init__(self, payload: dict[str, object]) -> None:
        self.payload = payload
        self.calls: list[tuple[str, ExtractionConfig]] = []

    @property
    def provider_name(self) -> str:
        return "stub"

    def extract(self, *, story_text: str, config: ExtractionConfig) -> dict[str, object]:
        self.calls.append((story_text, config))
        return self.payload


def test_extract_narrative_records_validates_provider_output() -> None:
    config = ExtractionConfig()
    provider = StubExtractionProvider(
        {
            "records": [
                {
                    "record_type": "character",
                    "canonical_name": "Tenar",
                    "summary": "Priestess of the Tombs.",
                    "attributes": {"roles": ["priestess"]},
                    "evidence": [{"excerpt_text": "Tenar", "relationship_type": "supports"}],
                }
            ]
        }
    )

    result = extract_narrative_records(
        story_text="Tenar kept the Nameless Ones.",
        provider=provider,
        config=config,
    )

    assert isinstance(result, ExtractionEnvelope)
    assert result.records[0].canonical_name == "Tenar"
    assert provider.calls == [("Tenar kept the Nameless Ones.", config)]


def test_extract_narrative_records_rejects_malformed_provider_payload() -> None:
    provider = StubExtractionProvider(
        {
            "records": [
                {
                    "record_type": "artifact",
                    "canonical_name": "The Ring",
                    "attributes": {},
                }
            ]
        }
    )

    try:
        extract_narrative_records(
            story_text="The ring was lost.",
            provider=provider,
            config=ExtractionConfig(),
        )
    except Exception as exc:
        assert "extract" in str(exc).lower()
    else:
        raise AssertionError("Expected malformed provider output to raise an extraction error.")
