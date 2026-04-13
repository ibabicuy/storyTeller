from __future__ import annotations

from app.db.models import CuratedRecord, EvidenceLink, NarrativeRecord, ProjectRevision, SourceSpan
from app.db.session import get_db_session, reset_all_tables
from app.repositories.projects import CreateProjectInput, create_project
from app.schemas.projects import ExplorationQueryParams
from app.services.project_exploration import (
    get_project_exploration_character_detail,
    list_project_exploration_characters,
    list_project_exploration_timeline,
    search_project_exploration,
)


def setup_function() -> None:
    reset_all_tables()


def test_list_project_exploration_characters_includes_aliases_related_entities_and_filters() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Ged and Vetch meet on Roke in Chapter 2.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        character = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A mage in training.",
            attributes_json={
                "aliases": ["Sparrowhawk"],
                "relationships": [{"targetName": "Vetch", "relationshipType": "ally"}],
            },
        )
        session.add(character)
        session.flush()
        span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=0,
            end_offset=3,
            excerpt_text="Ged",
            chapter_label="Chapter 2",
        )
        session.add(span)
        session.flush()
        session.add(
            EvidenceLink(
                narrative_record_id=character.id,
                source_span_id=span.id,
                relationship_type="supports",
            )
        )
        session.commit()

        items, filters = list_project_exploration_characters(
            session,
            project_id=project.id,
            params=ExplorationQueryParams(),
        )

        assert len(items) == 1
        assert items[0].aliases == ["Sparrowhawk"]
        assert items[0].related_entities == ["Vetch"]
        assert items[0].section_labels == ["Chapter 2"]
        assert filters.sections[0].value == "Chapter 2"
    finally:
        session.close()


def test_get_project_exploration_character_detail_keeps_evidence_and_canonical_fields() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Ged is called Sparrowhawk in Chapter 1.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id
        source = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A mage in training.",
            attributes_json={"aliases": ["Sparrowhawk"]},
        )
        session.add(source)
        session.flush()
        session.add(
            CuratedRecord(
                project_id=project.id,
                source_record_id=source.id,
                record_type="character",
                canonical_name="Ged Sparrowhawk",
                summary="Archmage of Earthsea.",
                attributes_json={"aliases": ["Ged", "Sparrowhawk"]},
                status="active",
            )
        )
        span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=0,
            end_offset=3,
            excerpt_text="Ged",
            chapter_label="Chapter 1",
        )
        session.add(span)
        session.flush()
        session.add(
            EvidenceLink(
                narrative_record_id=source.id,
                source_span_id=span.id,
                relationship_type="supports",
            )
        )
        session.commit()

        detail = get_project_exploration_character_detail(
            session,
            project_id=project.id,
            record_id=source.id,
        )

        assert detail is not None
        assert detail.canonical_name == "Ged Sparrowhawk"
        assert detail.aliases == ["Ged", "Sparrowhawk"]
        assert detail.evidence[0].chapter_label == "Chapter 1"
    finally:
        session.close()


def test_list_project_exploration_timeline_orders_known_events_first_and_marks_unknown_order() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Chapter 1 and Chapter 4 events.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id

        later = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="event",
            canonical_name="Storm Crossing",
            summary="Ged crosses the sea.",
            attributes_json={"participants": ["Ged"], "narrativeOrder": 4, "locationName": "Open Sea"},
        )
        earlier = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="event",
            canonical_name="School Arrival",
            summary="Ged reaches Roke.",
            attributes_json={"participants": ["Ged"], "narrativeOrder": 1, "locationName": "Roke"},
        )
        uncertain = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="event",
            canonical_name="Shadow Rumor",
            summary="Rumors spread.",
            attributes_json={"participants": ["Jasper"], "timeMarker": "unclear"},
        )
        session.add_all([later, earlier, uncertain])
        session.commit()

        items, _ = list_project_exploration_timeline(
            session,
            project_id=project.id,
            params=ExplorationQueryParams(),
        )

        assert [item.canonical_name for item in items] == [
            "School Arrival",
            "Storm Crossing",
            "Shadow Rumor",
        ]
        assert items[2].is_order_approximate is True
    finally:
        session.close()


def test_search_project_exploration_matches_aliases_and_respects_spoiler_boundary() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Chapter 2 and Chapter 7 events.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id

        character = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A mage in training.",
            attributes_json={"aliases": ["Sparrowhawk"]},
        )
        late_event = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="event",
            canonical_name="Dragon Parley",
            summary="Ged meets the dragon.",
            attributes_json={"participants": ["Ged"], "section": "Chapter 7"},
        )
        session.add_all([character, late_event])
        session.flush()
        character_span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=0,
            end_offset=3,
            excerpt_text="Ged",
            chapter_label="Chapter 2",
        )
        late_span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=4,
            end_offset=10,
            excerpt_text="dragon",
            chapter_label="Chapter 7",
        )
        session.add_all([character_span, late_span])
        session.flush()
        session.add_all(
            [
                EvidenceLink(
                    narrative_record_id=character.id,
                    source_span_id=character_span.id,
                    relationship_type="supports",
                ),
                EvidenceLink(
                    narrative_record_id=late_event.id,
                    source_span_id=late_span.id,
                    relationship_type="supports",
                ),
            ]
        )
        session.commit()

        results, _ = search_project_exploration(
            session,
            project_id=project.id,
            params=ExplorationQueryParams(q="sparrowhawk", spoilerBoundary="Chapter 3"),
        )
        spoiler_filtered, _ = search_project_exploration(
            session,
            project_id=project.id,
            params=ExplorationQueryParams(q="dragon", spoilerBoundary="Chapter 3"),
        )

        assert results[0].matched_on == ["aliases"]
        assert spoiler_filtered == []
    finally:
        session.close()
