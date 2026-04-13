from __future__ import annotations

from collections.abc import Iterable
from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.project_curation import CuratedRecordView, get_curated_record_detail, list_curated_records


def list_project_exploration_views(
    session: Session,
    *,
    project_id: UUID,
    record_types: Iterable[str],
) -> list[CuratedRecordView]:
    return list_curated_records(session, project_id=project_id, record_types=record_types)


def get_project_exploration_view_detail(
    session: Session,
    *,
    project_id: UUID,
    record_id: UUID,
    record_type: str,
) -> CuratedRecordView | None:
    return get_curated_record_detail(
        session,
        project_id=project_id,
        record_id=record_id,
        record_type=record_type,
    )
