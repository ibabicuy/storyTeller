from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.demo_projects import create_demo_project
from app.repositories.processing_runs import enqueue_processing_run, get_project_with_runs
from app.repositories.projects import (
    CreateProjectInput,
    autosave_project,
    create_project,
    get_project,
    get_project_for_update,
    list_projects,
)
from app.schemas.projects import (
    AutosaveProjectRequest,
    CuratedCharacterMergeRequest,
    CuratedRecordDetailResponse,
    CuratedRecordListItemResponse,
    CuratedRecordUpdateRequest,
    CuratedRelationshipUpdateRequest,
    CreateProjectTextRequest,
    ExplorationCharacterDetailResponse,
    ExplorationCharacterListResponse,
    ExplorationQueryParams,
    ExplorationRelationshipListResponse,
    ExplorationSearchResponse,
    ExplorationTimelineResponse,
    LoadDemoProjectRequest,
    NarrativeRecordListItemResponse,
    ProjectCreateResponse,
    ProcessingStatusResponse,
    ProjectOverviewResponse,
)
from app.storage.uploads import store_upload
from app.services.ingestion_status import build_processing_status
from app.services.project_curation import (
    get_project_curation_record_detail,
    list_project_curation_records,
    merge_project_curation_characters,
    remove_project_curation_character_relationship,
    update_project_curation_record,
    update_project_curation_character_relationship,
)
from app.services.project_exploration import (
    get_project_exploration_character_detail,
    list_project_exploration_characters,
    list_project_exploration_relationships_response,
    list_project_exploration_timeline_response,
    search_project_exploration_response,
)
from app.services.project_overview import build_project_create_response, build_project_overview
from app.services.project_records import list_project_records


router = APIRouter(prefix="/api/projects", tags=["projects"])


class EvidenceLinkCreateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    narrative_record_id: str = Field(validation_alias="narrativeRecordId")
    source_span_id: str = Field(validation_alias="sourceSpanId")


def get_session() -> Session:
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()


def _serialize_overview(project: Any) -> dict[str, Any]:
    return build_project_overview(project).model_dump(by_alias=True)


async def _create_upload_project(request: Request, session: Session) -> dict[str, Any]:
    form = await request.form()
    source_kind = form.get("sourceKind")
    story_file = form.get("storyFile")

    if source_kind != "uploaded_file" or story_file is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)

    title = form.get("title")
    description = form.get("description")
    if not isinstance(title, str) or not isinstance(description, str):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)

    file_bytes = await story_file.read()
    stored_upload = store_upload(
        filename=story_file.filename or "upload.bin",
        content_type=story_file.content_type,
        data=file_bytes,
    )
    project = create_project(
        session,
        CreateProjectInput(
            title=title,
            description=description,
            source_kind="uploaded_file",
            upload=stored_upload,
        ),
    )
    enqueue_processing_run(session, project=project, run_kind="initial")
    project_with_runs = get_project_with_runs(session, project.id)
    return build_project_create_response(project_with_runs).model_dump(by_alias=True)


@router.get("", response_model=list[ProjectOverviewResponse])
def list_projects_endpoint(
    session: Session = Depends(get_session),
):
    return [build_project_overview(project).model_dump(by_alias=True) for project in list_projects(session)]


@router.post("", status_code=status.HTTP_202_ACCEPTED, response_model=ProjectCreateResponse)
async def create_project_endpoint(
    request: Request,
    session: Session = Depends(get_session),
):
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("multipart/form-data"):
        return await _create_upload_project(request, session)

    try:
        payload = CreateProjectTextRequest.model_validate(await request.json())
    except ValidationError as exc:
        raise RequestValidationError(exc.errors()) from exc
    project = create_project(
        session,
        CreateProjectInput(
            title=payload.title,
            description=payload.description,
            source_kind=payload.source_kind,
            story_text=payload.story_text,
        ),
    )
    enqueue_processing_run(session, project=project, run_kind="initial")
    project_with_runs = get_project_with_runs(session, project.id)
    return build_project_create_response(project_with_runs).model_dump(by_alias=True)


@router.post("/upload", status_code=status.HTTP_202_ACCEPTED, response_model=ProjectCreateResponse)
async def create_project_upload_endpoint(
    request: Request,
    session: Session = Depends(get_session),
):
    return await _create_upload_project(request, session)


@router.post("/load-demo", status_code=status.HTTP_202_ACCEPTED, response_model=ProjectCreateResponse)
def load_demo_project_endpoint(
    payload: LoadDemoProjectRequest,
    session: Session = Depends(get_session),
):
    project = create_demo_project(session, payload.fixture_key)
    return build_project_create_response(project).model_dump(by_alias=True)


@router.get("/{project_id}/processing-status", response_model=ProcessingStatusResponse)
def get_processing_status(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    project = get_project_with_runs(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return build_processing_status(project)


@router.post("/{project_id}/processing-runs", status_code=status.HTTP_202_ACCEPTED)
def rerun_project_processing(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    project = get_project_for_update(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    enqueue_processing_run(session, project=project, run_kind="rerun")
    project_with_runs = get_project_with_runs(session, project_id)
    return build_processing_status(project_with_runs).model_dump(by_alias=True)


@router.get("/{project_id}", response_model=ProjectCreateResponse)
def get_project_endpoint(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return build_project_create_response(project)


def _list_project_records_or_404(
    *,
    project_id: UUID,
    record_types: tuple[str, ...],
    session: Session,
) -> list[dict[str, Any]]:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    return [
        item.model_dump(by_alias=True)
        for item in list_project_records(session, project_id=project_id, record_types=record_types)
    ]


def _list_project_curation_records_or_404(
    *,
    project_id: UUID,
    record_types: tuple[str, ...],
    session: Session,
) -> list[dict[str, Any]]:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    return [
        item.model_dump(by_alias=True)
        for item in list_project_curation_records(
            session,
            project_id=project_id,
            record_types=record_types,
        )
    ]


def _get_project_curation_record_detail_or_404(
    *,
    project_id: UUID,
    record_id: UUID,
    record_type: str,
    session: Session,
) -> dict[str, Any]:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    detail = get_project_curation_record_detail(
        session,
        project_id=project_id,
        record_id=record_id,
        record_type=record_type,
    )
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return detail.model_dump(by_alias=True)


def _update_project_curation_record_or_404(
    *,
    project_id: UUID,
    record_id: UUID,
    record_type: str,
    payload: CuratedRecordUpdateRequest,
    session: Session,
) -> dict[str, Any]:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    detail = update_project_curation_record(
        session,
        project_id=project_id,
        record_id=record_id,
        record_type=record_type,
        canonical_name=payload.canonical_name,
        summary=payload.summary,
        attributes=payload.attributes,
    )
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return detail.model_dump(by_alias=True)


def _merge_project_curation_characters_or_404(
    *,
    project_id: UUID,
    payload: CuratedCharacterMergeRequest,
    session: Session,
) -> dict[str, Any]:
    detail = merge_project_curation_characters(
        session,
        project_id=project_id,
        winner_record_id=UUID(payload.winner_record_id),
        loser_record_id=UUID(payload.loser_record_id),
    )
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Character not found")
    return detail.model_dump(by_alias=True)


def _update_character_relationship_or_404(
    *,
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
    payload: CuratedRelationshipUpdateRequest,
    session: Session,
) -> dict[str, Any]:
    detail = update_project_curation_character_relationship(
        session,
        project_id=project_id,
        record_id=record_id,
        relationship_id=relationship_id,
        target_name=payload.target_name,
        relationship_type=payload.relationship_type,
        summary=payload.summary,
    )
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Relationship not found")
    return detail.model_dump(by_alias=True)


def _remove_character_relationship_or_404(
    *,
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
    session: Session,
) -> dict[str, Any]:
    detail = remove_project_curation_character_relationship(
        session,
        project_id=project_id,
        record_id=record_id,
        relationship_id=relationship_id,
    )
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Relationship not found")
    return detail.model_dump(by_alias=True)


def _list_project_exploration_characters_or_404(
    *,
    project_id: UUID,
    params: ExplorationQueryParams,
    session: Session,
) -> ExplorationCharacterListResponse:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    items, filters = list_project_exploration_characters(
        session,
        project_id=project_id,
        params=params,
    )
    return ExplorationCharacterListResponse(items=items, filters=filters)


def _get_project_exploration_character_detail_or_404(
    *,
    project_id: UUID,
    record_id: UUID,
    session: Session,
) -> ExplorationCharacterDetailResponse:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    detail = get_project_exploration_character_detail(
        session,
        project_id=project_id,
        record_id=record_id,
    )
    if detail is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return detail


@router.get("/{project_id}/characters", response_model=list[NarrativeRecordListItemResponse])
def get_project_characters(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    return _list_project_records_or_404(
        project_id=project_id,
        record_types=("character",),
        session=session,
    )


@router.get("/{project_id}/events", response_model=list[NarrativeRecordListItemResponse])
def get_project_events(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    return _list_project_records_or_404(
        project_id=project_id,
        record_types=("event",),
        session=session,
    )


@router.get("/{project_id}/locations", response_model=list[NarrativeRecordListItemResponse])
def get_project_locations(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    return _list_project_records_or_404(
        project_id=project_id,
        record_types=("location", "organization"),
        session=session,
    )


@router.get(
    "/{project_id}/exploration/characters",
    response_model=ExplorationCharacterListResponse,
)
def get_project_exploration_characters(
    project_id: UUID,
    params: ExplorationQueryParams = Depends(),
    session: Session = Depends(get_session),
):
    return _list_project_exploration_characters_or_404(
        project_id=project_id,
        params=params,
        session=session,
    )


@router.get(
    "/{project_id}/exploration/characters/{record_id}",
    response_model=ExplorationCharacterDetailResponse,
)
def get_project_exploration_character_detail_endpoint(
    project_id: UUID,
    record_id: UUID,
    session: Session = Depends(get_session),
):
    return _get_project_exploration_character_detail_or_404(
        project_id=project_id,
        record_id=record_id,
        session=session,
    )


@router.get(
    "/{project_id}/exploration/timeline",
    response_model=ExplorationTimelineResponse,
)
def get_project_exploration_timeline(
    project_id: UUID,
    params: ExplorationQueryParams = Depends(),
    session: Session = Depends(get_session),
):
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return list_project_exploration_timeline_response(
        session,
        project_id=project_id,
        params=params,
    )


@router.get(
    "/{project_id}/exploration/search",
    response_model=ExplorationSearchResponse,
)
def get_project_exploration_search(
    project_id: UUID,
    params: ExplorationQueryParams = Depends(),
    session: Session = Depends(get_session),
):
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return search_project_exploration_response(
        session,
        project_id=project_id,
        params=params,
    )


@router.get(
    "/{project_id}/exploration/relationships",
    response_model=ExplorationRelationshipListResponse,
)
def get_project_exploration_relationships(
    project_id: UUID,
    params: ExplorationQueryParams = Depends(),
    session: Session = Depends(get_session),
):
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return list_project_exploration_relationships_response(
        session,
        project_id=project_id,
        params=params,
    )


@router.get("/{project_id}/curation/characters", response_model=list[CuratedRecordListItemResponse])
def get_project_curation_characters(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    return _list_project_curation_records_or_404(
        project_id=project_id,
        record_types=("character",),
        session=session,
    )


@router.get(
    "/{project_id}/curation/characters/{record_id}",
    response_model=CuratedRecordDetailResponse,
)
def get_project_curation_character_detail(
    project_id: UUID,
    record_id: UUID,
    session: Session = Depends(get_session),
):
    return _get_project_curation_record_detail_or_404(
        project_id=project_id,
        record_id=record_id,
        record_type="character",
        session=session,
    )


@router.get("/{project_id}/curation/events", response_model=list[CuratedRecordListItemResponse])
def get_project_curation_events(
    project_id: UUID,
    session: Session = Depends(get_session),
):
    return _list_project_curation_records_or_404(
        project_id=project_id,
        record_types=("event",),
        session=session,
    )


@router.get(
    "/{project_id}/curation/events/{record_id}",
    response_model=CuratedRecordDetailResponse,
)
def get_project_curation_event_detail(
    project_id: UUID,
    record_id: UUID,
    session: Session = Depends(get_session),
):
    return _get_project_curation_record_detail_or_404(
        project_id=project_id,
        record_id=record_id,
        record_type="event",
        session=session,
    )


@router.patch(
    "/{project_id}/curation/characters/{record_id}",
    response_model=CuratedRecordDetailResponse,
)
def patch_project_curation_character(
    project_id: UUID,
    record_id: UUID,
    payload: CuratedRecordUpdateRequest,
    session: Session = Depends(get_session),
):
    return _update_project_curation_record_or_404(
        project_id=project_id,
        record_id=record_id,
        record_type="character",
        payload=payload,
        session=session,
    )


@router.patch(
    "/{project_id}/curation/events/{record_id}",
    response_model=CuratedRecordDetailResponse,
)
def patch_project_curation_event(
    project_id: UUID,
    record_id: UUID,
    payload: CuratedRecordUpdateRequest,
    session: Session = Depends(get_session),
):
    return _update_project_curation_record_or_404(
        project_id=project_id,
        record_id=record_id,
        record_type="event",
        payload=payload,
        session=session,
    )


@router.post(
    "/{project_id}/curation/characters/merge",
    response_model=CuratedRecordDetailResponse,
)
def merge_project_curation_character(
    project_id: UUID,
    payload: CuratedCharacterMergeRequest,
    session: Session = Depends(get_session),
):
    return _merge_project_curation_characters_or_404(
        project_id=project_id,
        payload=payload,
        session=session,
    )


@router.patch(
    "/{project_id}/curation/characters/{record_id}/relationships/{relationship_id}",
    response_model=CuratedRecordDetailResponse,
)
def patch_project_curation_character_relationship(
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
    payload: CuratedRelationshipUpdateRequest,
    session: Session = Depends(get_session),
):
    return _update_character_relationship_or_404(
        project_id=project_id,
        record_id=record_id,
        relationship_id=relationship_id,
        payload=payload,
        session=session,
    )


@router.delete(
    "/{project_id}/curation/characters/{record_id}/relationships/{relationship_id}",
    response_model=CuratedRecordDetailResponse,
)
def delete_project_curation_character_relationship(
    project_id: UUID,
    record_id: UUID,
    relationship_id: str,
    session: Session = Depends(get_session),
):
    return _remove_character_relationship_or_404(
        project_id=project_id,
        record_id=record_id,
        relationship_id=relationship_id,
        session=session,
    )


def _autosave_or_404(
    *,
    project_id: UUID,
    payload: AutosaveProjectRequest,
    session: Session,
) -> dict[str, Any]:
    project = autosave_project(
        session,
        project_id,
        description=payload.description,
        story_text=payload.story_text,
    )
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return _serialize_overview(project)


@router.patch("/{project_id}")
def autosave_project_endpoint(
    project_id: UUID,
    payload: AutosaveProjectRequest,
    session: Session = Depends(get_session),
):
    return _autosave_or_404(project_id=project_id, payload=payload, session=session)


@router.patch("/{project_id}/autosave")
def autosave_project_alias_endpoint(
    project_id: UUID,
    payload: AutosaveProjectRequest,
    session: Session = Depends(get_session),
):
    return _autosave_or_404(project_id=project_id, payload=payload, session=session)


@router.post("/{project_id}/evidence-links", status_code=status.HTTP_201_CREATED)
def create_evidence_link(
    project_id: UUID,
    payload: EvidenceLinkCreateRequest,
    session: Session = Depends(get_session),
):
    del project_id, payload, session
    return Response(status_code=status.HTTP_201_CREATED)
