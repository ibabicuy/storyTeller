from __future__ import annotations


def test_evidence_links_require_narrative_record_and_source_span(api_client) -> None:
    create_response = api_client.post(
        "/api/projects",
        json={
            "title": "Dune",
            "description": "Imperial politics on Arrakis.",
            "sourceKind": "pasted_text",
            "storyText": "A beginning is the time for taking the most delicate care...",
        },
    )
    assert create_response.status_code == 202

    project = create_response.json()

    missing_source_span = api_client.post(
        f"/api/projects/{project['projectId']}/evidence-links",
        json={
            "narrativeRecordId": "record-001",
        },
    )
    assert missing_source_span.status_code == 422

    missing_narrative_record = api_client.post(
        f"/api/projects/{project['projectId']}/evidence-links",
        json={
            "sourceSpanId": "span-001",
        },
    )
    assert missing_narrative_record.status_code == 422

    missing_both = api_client.post(
        f"/api/projects/{project['projectId']}/evidence-links",
        json={},
    )
    assert missing_both.status_code == 422
