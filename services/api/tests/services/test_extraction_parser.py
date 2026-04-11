from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.services.extraction.types import ExtractionEnvelope


def test_extraction_envelope_accepts_supported_record_kinds() -> None:
    envelope = ExtractionEnvelope.model_validate(
        {
            "records": [
                {
                    "record_type": "character",
                    "canonical_name": "Ged",
                    "summary": "A mage from Gont.",
                    "attributes": {
                        "aliases": ["Sparrowhawk"],
                        "traits": ["proud"],
                        "roles": ["wizard"],
                    },
                    "evidence": [{"excerpt_text": "Ged spoke the true name."}],
                },
                {
                    "record_type": "event",
                    "canonical_name": "Summoning of the shadow",
                    "attributes": {
                        "participant_names": ["Ged"],
                        "location_name": "Roke",
                        "time_marker": "Act 1",
                    },
                },
                {
                    "record_type": "location",
                    "canonical_name": "Roke",
                    "summary": "The island school of wizardry.",
                },
                {
                    "record_type": "organization",
                    "canonical_name": "School of Wizardry",
                    "attributes": {"member_names": ["Ged"]},
                },
            ]
        }
    )

    assert [record.record_type for record in envelope.records] == [
        "character",
        "event",
        "location",
        "organization",
    ]
    assert envelope.records[0].evidence[0].excerpt_text == "Ged spoke the true name."


def test_extraction_envelope_rejects_unknown_record_kinds() -> None:
    with pytest.raises(ValidationError):
        ExtractionEnvelope.model_validate(
            {
                "records": [
                    {
                        "record_type": "artifact",
                        "canonical_name": "Ring of Erreth-Akbe",
                    }
                ]
            }
        )


def test_extraction_envelope_rejects_malformed_evidence_payloads() -> None:
    with pytest.raises(ValidationError):
        ExtractionEnvelope.model_validate(
            {
                "records": [
                    {
                        "record_type": "character",
                        "canonical_name": "Tenar",
                        "evidence": [{"excerpt_text": 42}],
                    }
                ]
            }
        )
