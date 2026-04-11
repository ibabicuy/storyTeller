from __future__ import annotations

from app.schemas.projects import NarrativeRecordListItemResponse


def test_narrative_record_list_item_response_uses_camel_case_contract() -> None:
    payload = NarrativeRecordListItemResponse(
        recordType="character",
        canonicalName="Ged",
        summary="A mage from Gont.",
        attributes={"roles": ["wizard"]},
        evidenceCount=2,
    ).model_dump(by_alias=True)

    assert payload == {
        "recordType": "character",
        "canonicalName": "Ged",
        "summary": "A mage from Gont.",
        "attributes": {"roles": ["wizard"]},
        "evidenceCount": 2,
    }
