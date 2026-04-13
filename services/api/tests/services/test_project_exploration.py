from __future__ import annotations

from app.db.models import CuratedRecord, EvidenceLink, NarrativeRecord, ProjectRevision, SourceSpan
from app.db.session import get_db_session, reset_all_tables
from app.repositories.projects import CreateProjectInput, create_project
from app.schemas.projects import ExplorationQueryParams
from app.services.project_exploration import (
    get_project_exploration_character_detail,
    list_project_exploration_characters,
    list_project_exploration_relationships,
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


def test_list_project_exploration_relationships() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Ged and Vetch meet on Roke.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id

        ged = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A powerful wizard.",
            attributes_json={
                "aliases": ["Sparrowhawk"],
                "relationships": [
                    {"targetName": "Vetch", "relationshipType": "ally", "summary": "Friends from Roke"},
                ],
            },
        )
        vetch = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Vetch",
            summary="A loyal friend.",
            attributes_json={
                "relationships": [
                    {"targetName": "Ged", "relationshipType": "ally"},
                ],
            },
        )
        session.add_all([ged, vetch])
        session.flush()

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
                narrative_record_id=ged.id,
                source_span_id=span.id,
                relationship_type="supports",
            )
        )
        session.commit()

        items, filters = list_project_exploration_relationships(
            session,
            project_id=project.id,
            params=ExplorationQueryParams(),
        )

        assert len(items) >= 2
        ged_rel = next(item for item in items if item.source_canonical_name == "Ged")
        assert ged_rel.target_canonical_name == "Vetch"
        assert ged_rel.relationship_type == "ally"
        assert ged_rel.summary == "Friends from Roke"
        # Vetch record exists, so target_record_id should be resolved
        assert ged_rel.target_record_id != ""

        vetch_rel = next(item for item in items if item.source_canonical_name == "Vetch")
        assert vetch_rel.target_canonical_name == "Ged"
        assert vetch_rel.target_record_id != ""

        assert filters is not None
    finally:
        session.close()


def test_character_detail_structured_relationships() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Ged and Vetch meet on Roke.",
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
            summary="A mage.",
            attributes_json={
                "relationships": [
                    {"targetName": "Vetch", "relationshipType": "ally"},
                ],
            },
        )
        session.add(character)
        session.commit()

        detail = get_project_exploration_character_detail(
            session,
            project_id=project.id,
            record_id=character.id,
        )

        assert detail is not None
        assert hasattr(detail, "relationships")
        assert len(detail.relationships) == 1
        assert detail.relationships[0].relationship_type == "ally"
        assert detail.relationships[0].source_record_id != ""
        assert detail.relationships[0].target_canonical_name == "Vetch"
    finally:
        session.close()


def test_character_detail_includes_knowledge_facts() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Ged is called Sparrowhawk. He became Archmage.",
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
            summary="A powerful wizard.",
            attributes_json={
                "aliases": ["Sparrowhawk"],
                "roles": ["Archmage"],
                "relationships": [
                    {"targetName": "Vetch", "relationshipType": "ally", "summary": "Friends from Roke"},
                ],
            },
        )
        session.add(character)
        session.flush()

        span1 = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=0,
            end_offset=10,
            excerpt_text="Ged is called Sparrowhawk",
            chapter_label="Chapter 1",
        )
        span2 = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=27,
            end_offset=48,
            excerpt_text="He became Archmage",
            chapter_label="Chapter 3",
        )
        session.add_all([span1, span2])
        session.flush()
        session.add_all([
            EvidenceLink(
                narrative_record_id=character.id,
                source_span_id=span1.id,
                relationship_type="supports",
            ),
            EvidenceLink(
                narrative_record_id=character.id,
                source_span_id=span2.id,
                relationship_type="supports",
            ),
        ])
        session.commit()

        detail = get_project_exploration_character_detail(
            session,
            project_id=project.id,
            record_id=character.id,
        )

        assert detail is not None
        assert hasattr(detail, "knowledge_facts")
        assert len(detail.knowledge_facts) >= 3  # summary + role + relationship
        descriptions = [f.description for f in detail.knowledge_facts]
        assert "A powerful wizard." in descriptions
        assert any("Archmage" in d for d in descriptions)
        assert any("Vetch" in d for d in descriptions)
        # No duplicate descriptions
        assert len(descriptions) == len(set(descriptions))
    finally:
        session.close()


def test_relationship_list_respects_filters() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Chapter 1 and Chapter 5 events.",
            ),
        )
        revision = ProjectRevision(project_id=project.id, revision_number=2, change_summary="Extraction")
        session.add(revision)
        session.flush()
        project.active_revision_id = revision.id

        early_char = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Ged",
            summary="A mage.",
            attributes_json={
                "relationships": [
                    {"targetName": "Vetch", "relationshipType": "ally"},
                ],
            },
        )
        late_char = NarrativeRecord(
            project_id=project.id,
            project_revision_id=revision.id,
            record_type="character",
            canonical_name="Cob",
            summary="A villain.",
            attributes_json={
                "relationships": [
                    {"targetName": "Ged", "relationshipType": "enemy"},
                ],
            },
        )
        session.add_all([early_char, late_char])
        session.flush()

        early_span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=0,
            end_offset=3,
            excerpt_text="Ged",
            chapter_label="Chapter 1",
        )
        late_span = SourceSpan(
            source_document_id=project.source_documents[0].id,
            start_offset=4,
            end_offset=7,
            excerpt_text="Cob",
            chapter_label="Chapter 5",
        )
        session.add_all([early_span, late_span])
        session.flush()
        session.add_all([
            EvidenceLink(
                narrative_record_id=early_char.id,
                source_span_id=early_span.id,
                relationship_type="supports",
            ),
            EvidenceLink(
                narrative_record_id=late_char.id,
                source_span_id=late_span.id,
                relationship_type="supports",
            ),
        ])
        session.commit()

        items, _ = list_project_exploration_relationships(
            session,
            project_id=project.id,
            params=ExplorationQueryParams(spoilerBoundary="Chapter 2"),
        )

        source_names = [item.source_canonical_name for item in items]
        assert "Ged" in source_names
        assert "Cob" not in source_names
    finally:
        session.close()


def test_relationship_target_resolution_no_match() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="Ged meets a stranger.",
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
            summary="A mage.",
            attributes_json={
                "relationships": [
                    {"targetName": "Unknown Person", "relationshipType": "acquaintance"},
                ],
            },
        )
        session.add(character)
        session.commit()

        items, _ = list_project_exploration_relationships(
            session,
            project_id=project.id,
            params=ExplorationQueryParams(),
        )

        assert len(items) == 1
        assert items[0].target_record_id == ""
        assert items[0].target_record_type == "character"
        assert items[0].target_canonical_name == "Unknown Person"
    finally:
        session.close()


def test_character_no_relationships_returns_empty_arrays() -> None:
    session = get_db_session()
    try:
        project = create_project(
            session,
            CreateProjectInput(
                title="Earthsea",
                description="Wizard notes.",
                source_kind="pasted_text",
                story_text="A lone character.",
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
            canonical_name="Hermit",
            summary="Lives alone.",
            attributes_json={},
        )
        session.add(character)
        session.commit()

        detail = get_project_exploration_character_detail(
            session,
            project_id=project.id,
            record_id=character.id,
        )

        assert detail is not None
        assert detail.relationships == []
        assert detail.knowledge_facts is not None
        # Should still have at least the summary as a knowledge fact
        assert any(f.description == "Lives alone." for f in detail.knowledge_facts)
    finally:
        session.close()
