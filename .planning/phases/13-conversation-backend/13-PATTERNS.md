# Phase 13: Conversation Backend - Pattern Map

**Mapped:** 2026-05-22
**Files analyzed:** 12 new/modified files
**Analogs found:** 11 / 12

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `services/api/app/api/conversations.py` | controller | request-response + streaming | `services/api/app/api/arcs.py` | role-match (CRUD) + `services/api/app/api/retrieval.py` (error handling) |
| `services/api/app/repositories/conversations.py` | repository | CRUD | `services/api/app/repositories/arcs.py` | exact |
| `services/api/app/services/conversation/config.py` | config | — | `services/api/app/services/indexing/config.py` | exact |
| `services/api/app/services/conversation/base.py` | service/protocol | — | `services/api/app/services/indexing/base.py` | exact |
| `services/api/app/services/conversation/ollama_provider.py` | service | streaming | `services/api/app/services/indexing/ollama_provider.py` | role-match (streaming variant) |
| `services/api/app/services/conversation/openai_provider.py` | service | streaming | `services/api/app/services/indexing/ollama_provider.py` | role-match |
| `services/api/app/services/conversation/retrieval.py` | service | CRUD + transform | `services/api/app/api/retrieval.py` | role-match |
| `services/api/app/services/conversation/prompt.py` | utility | transform | `services/api/app/services/indexing/config.py` (env pattern) | partial |
| `services/api/app/schemas/conversations.py` | schema | — | `services/api/app/schemas/arcs.py` | exact |
| `services/api/app/db/models.py` (additions) | model | CRUD | `services/api/app/db/models.py` (StoryArc, CuratedRecord) | exact |
| `services/api/alembic/versions/0004_conversation_tables.py` | migration | — | `services/api/alembic/versions/0003_arc_data_foundation.py` | exact |
| `services/api/app/main.py` (modification) | config | — | `services/api/app/main.py` (existing pattern) | exact |

---

## Pattern Assignments

### `services/api/app/api/conversations.py` (controller, request-response + streaming)

**Primary analog:** `services/api/app/api/arcs.py`
**Secondary analog (error/retrieval pattern):** `services/api/app/api/retrieval.py`

**Imports pattern** (`arcs.py` lines 1-30):
```python
from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.sse import EventSourceResponse, ServerSentEvent   # NEW for streaming
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.repositories.conversations import (
    create_session,
    get_session_with_messages,
    list_sessions,
    delete_session,
    append_message,
)
from app.repositories.projects import get_project
from app.schemas.conversations import (
    SessionCreateRequest,
    MessageSendRequest,
    SessionResponse,
    SessionListItemResponse,
)

router = APIRouter(prefix="/api/projects", tags=["conversations"])
```

**Session dependency pattern** (`arcs.py` lines 34-39):
```python
def get_session() -> Session:
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()
```

**Project guard pattern** (`arcs.py` lines 42-47):
```python
def _check_project_or_404(project_id: UUID, session: Session) -> None:
    project = get_project(session, project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )
```

**Standard GET/POST/DELETE endpoint pattern** (`arcs.py` lines 87-163):
```python
@router.get("/{project_id}/arcs")
def list_arcs_endpoint(
    project_id: UUID,
    session: Session = Depends(get_session),
) -> list[dict[str, Any]]:
    _check_project_or_404(project_id, session)
    arcs = list_arcs(session, project_id=project_id)
    return [_serialize_arc_list_item(arc) for arc in arcs]


@router.post("/{project_id}/arcs", status_code=status.HTTP_201_CREATED)
def create_arc_endpoint(
    project_id: UUID,
    body: ArcCreateRequest,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    _check_project_or_404(project_id, session)
    arc = create_arc(session, project_id=project_id, name=body.name, description=body.description)
    return _serialize_arc(arc)


@router.delete("/{project_id}/arcs/{arc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_arc_endpoint(
    project_id: UUID,
    arc_id: UUID,
    session: Session = Depends(get_session),
) -> Response:
    _check_project_or_404(project_id, session)
    deleted = delete_arc(session, project_id=project_id, arc_id=arc_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
```

**Streaming endpoint pattern** (from RESEARCH.md Pattern 3 — no existing analog):
```python
@router.post(
    "/{project_id}/conversations/{session_id}/messages",
    response_class=EventSourceResponse,
)
async def send_message(
    project_id: UUID,
    session_id: UUID,
    body: MessageSendRequest,
    db: Session = Depends(get_session),
) -> EventSourceResponse:
    # All DB + retrieval work done BEFORE generator starts (avoids sync-in-async pitfall)
    conv_session = get_session_with_messages(db, project_id=project_id, session_id=session_id)
    if conv_session is None:
        raise HTTPException(status_code=404, detail="Conversation session not found")
    append_message(db, session_id=session_id, role="user", content=body.content)
    db.commit()
    context_chunks = await anyio.to_thread.run_sync(
        lambda: retrieve_bounded_context(...)
    )
    messages = build_messages(conv_session, context_chunks, body.content)
    config = load_conversation_config()
    provider = get_conversation_provider(config)

    async def generate():
        accumulated = []
        try:
            async for token in provider.stream_chat(messages, config):
                accumulated.append(token)
                yield ServerSentEvent(data={"token": token})
            full_content = "".join(accumulated)
            # Post-stream DB write uses a new session to avoid DetachedInstanceError
            with get_db_session() as post_db:
                append_message(post_db, session_id=session_id, role="assistant", content=full_content)
                post_db.commit()
            yield ServerSentEvent(event="done", data={})
        except Exception as exc:
            yield ServerSentEvent(event="error", data={"detail": str(exc)})

    return EventSourceResponse(generate())
```

**Error handling pattern** (`retrieval.py` lines 138-150):
```python
    except EmbeddingError as exc:
        logger.warning("Retrieval failed for project %s: %s", project_id, exc)
        raise HTTPException(status_code=503, detail=f"Embedding provider unavailable: {exc}") from exc
    except Exception as exc:
        logger.exception("Retrieval error for project %s", project_id)
        raise HTTPException(status_code=500, detail="Retrieval failed due to an internal error.") from exc
```

---

### `services/api/app/repositories/conversations.py` (repository, CRUD)

**Analog:** `services/api/app/repositories/arcs.py`

**Imports pattern** (`arcs.py` lines 1-9):
```python
from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.db.models import ConversationSession, ConversationMessage
```

**Create pattern** (`arcs.py` lines 40-57):
```python
def create_arc(
    session: Session,
    *,
    project_id: UUID,
    name: str,
    description: str | None,
) -> StoryArc:
    arc = StoryArc(
        id=uuid4(),
        project_id=project_id,
        name=name,
        description=description,
        origin="manual",
    )
    session.add(arc)
    session.flush()
    session.commit()
    return get_arc(session, project_id=project_id, arc_id=arc.id)  # type: ignore[return-value]
```

**Get with eager-load pattern** (`arcs.py` lines 20-26):
```python
def get_arc(session: Session, *, project_id: UUID, arc_id: UUID) -> StoryArc | None:
    return session.execute(
        select(StoryArc)
        .options(selectinload(StoryArc.arc_events).selectinload(StoryArcEvent.event))
        .where(StoryArc.id == arc_id)
        .where(StoryArc.project_id == project_id)
    ).scalar_one_or_none()
```

**List pattern** (`arcs.py` lines 29-37):
```python
def list_arcs(session: Session, *, project_id: UUID) -> list[StoryArc]:
    return list(
        session.execute(
            select(StoryArc)
            .options(selectinload(StoryArc.arc_events))
            .where(StoryArc.project_id == project_id)
            .order_by(StoryArc.created_at.asc())
        ).scalars().all()
    )
```

**Delete pattern** (`arcs.py` lines 81-91):
```python
def delete_arc(session: Session, *, project_id: UUID, arc_id: UUID) -> bool:
    arc = session.execute(
        select(StoryArc)
        .where(StoryArc.id == arc_id)
        .where(StoryArc.project_id == project_id)
    ).scalar_one_or_none()
    if arc is None:
        return False
    session.delete(arc)
    session.commit()
    return True
```

**Domain exception pattern** (`arcs.py` lines 13-18):
```python
class ArcEventAlreadyMember(Exception):
    """Raised when an event is already a member of the arc."""


class ArcEventNotFound(Exception):
    """Raised when an event membership does not exist in the arc."""
```
Apply: `class InvalidCharacterRecord(Exception)` for non-character `record_type` validation (Pitfall 5).

---

### `services/api/app/services/conversation/config.py` (config)

**Analog:** `services/api/app/services/indexing/config.py` (exact clone with renamed identifiers)

**Full pattern** (`config.py` lines 1-52):
```python
from __future__ import annotations

import os
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

EmbeddingProviderName = Literal["ollama", "openai"]  # → ConversationProviderName


class EmbeddingConfig(BaseModel):                    # → ConversationConfig
    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    provider: EmbeddingProviderName = "ollama"
    model: str = "nomic-embed-text"                  # → "llama3.2"
    base_url: str = Field(
        default="http://ollama:11434",
        validation_alias="baseUrl",
        serialization_alias="baseUrl",
    )
    # Remove: dimensions, chunk_size, chunk_overlap
    # Add:   num_ctx: int = 4096
    allow_paid_provider: bool = Field(
        default=False,
        validation_alias="allowPaidProvider",
        serialization_alias="allowPaidProvider",
    )

    @model_validator(mode="after")
    def validate_provider_safety(self) -> "EmbeddingConfig":
        if self.provider == "openai" and not self.allow_paid_provider:
            raise ValueError(
                "Paid providers require allowPaidProvider=true ..."
            )
        return self


def load_embedding_config() -> EmbeddingConfig:          # → load_conversation_config
    provider = os.getenv("STORYTELLER_EMBEDDING_PROVIDER", "ollama")  # → STORYTELLER_CONVERSATION_PROVIDER
    allow_paid = provider == "openai"
    return EmbeddingConfig(
        provider=provider,
        model=os.getenv("STORYTELLER_EMBEDDING_MODEL", "nomic-embed-text"),  # → STORYTELLER_CONVERSATION_MODEL / "llama3.2"
        **{"baseUrl": os.getenv("STORYTELLER_EMBEDDING_BASE_URL", "http://ollama:11434")},  # → STORYTELLER_CONVERSATION_BASE_URL
        **{"allowPaidProvider": allow_paid},
    )
```

---

### `services/api/app/services/conversation/base.py` (service protocol + factory)

**Analog:** `services/api/app/services/indexing/base.py` (exact structure)

**Full pattern** (`base.py` lines 1-28):
```python
from __future__ import annotations

from typing import Protocol

from app.services.indexing.config import EmbeddingConfig  # → ConversationConfig


class EmbeddingError(RuntimeError):        # → ConversationError
    pass


class EmbeddingProvider(Protocol):         # → ConversationProvider
    @property
    def provider_name(self) -> str: ...
    # Add: stream_chat(messages, config) -> AsyncIterator[str] ...


def get_embedding_provider(config: EmbeddingConfig) -> "EmbeddingProvider":  # → get_conversation_provider
    if config.provider == "ollama":
        from app.services.indexing.ollama_provider import OllamaEmbeddingProvider  # → OllamaConversationProvider
        return OllamaEmbeddingProvider()
    if config.provider == "openai":
        from app.services.indexing.openai_provider import OpenAIEmbeddingProvider  # → OpenAIConversationProvider
        return OpenAIEmbeddingProvider()
    raise EmbeddingError(
        f"Embedding provider '{config.provider}' is configured but not implemented."
    )
```

---

### `services/api/app/services/conversation/ollama_provider.py` (service, streaming)

**Analog:** `services/api/app/services/indexing/ollama_provider.py` (structure) + RESEARCH.md Pattern 2 (streaming specifics)

**Structure from** (`ollama_provider.py` lines 1-17):
```python
from __future__ import annotations

from app.services.indexing.config import EmbeddingConfig  # → ConversationConfig


class OllamaEmbeddingProvider:                            # → OllamaConversationProvider
    @property
    def provider_name(self) -> str:
        return "ollama"

    def get_llama_embed_model(self, config: EmbeddingConfig):  # → async def stream_chat(messages, config) -> AsyncIterator[str]
        from llama_index.embeddings.ollama import OllamaEmbedding
        return OllamaEmbedding(model_name=config.model, base_url=config.base_url)
```

**Streaming body** (RESEARCH.md Pattern 2, verified against `ollama._client.py`):
```python
import ollama
from collections.abc import AsyncIterator

async def stream_chat(
    self,
    messages: list[dict],
    config: "ConversationConfig",
) -> AsyncIterator[str]:
    client = ollama.AsyncClient(host=config.base_url)
    async for chunk in await client.chat(
        model=config.model,
        messages=messages,
        stream=True,
        options=ollama.Options(num_ctx=config.num_ctx),
    ):
        token = chunk.message.content
        if token:
            yield token
```

---

### `services/api/app/services/conversation/openai_provider.py` (service, streaming)

**Analog:** `services/api/app/services/indexing/ollama_provider.py` (same Protocol shape)

No existing OpenAI async streaming provider in codebase. Use same Protocol shape as `OllamaConversationProvider` with `openai.AsyncOpenAI().chat.completions.create(stream=True)`. See RESEARCH.md for provider switch pattern.

---

### `services/api/app/services/conversation/retrieval.py` (service, CRUD + transform)

**Analog:** `services/api/app/api/retrieval.py`

**PGVectorStore construction pattern** (`retrieval.py` lines 103-131):
```python
from urllib.parse import urlparse as _urlparse

def _pg_params(url: str) -> dict:
    u = url
    if "+" in u.split("://")[0]:
        _, rest = u.split("://", 1)
        u = f"postgresql://{rest}"
    p = _urlparse(u)
    return {
        "host": p.hostname or "localhost",
        "port": p.port or 5432,
        "database": p.path.lstrip("/"),
        "user": p.username or "",
        "password": p.password or "",
    }

pg = _pg_params(db_url)
vector_store = PGVectorStore.from_params(
    host=pg["host"],
    port=pg["port"],
    database=pg["database"],
    user=pg["user"],
    password=pg["password"],
    table_name=_revision_table_name(revision_id),
    embed_dim=embedding_config.dimensions,
    hnsw_kwargs={
        "hnsw_ef_search": 40,
        "hnsw_dist_method": "vector_cosine_ops",
    },
)
```

**Node result extraction pattern** (`retrieval.py` lines 152-162):
```python
results = [
    ChunkResult(
        text=ns.node.text,
        score=float(ns.score) if ns.score is not None else 0.0,
        chunk_index=int(ns.node.metadata.get("chunk_index", 0)),
        char_offset_start=int(ns.node.metadata.get("char_offset_start", 0)),
        char_offset_end=int(ns.node.metadata.get("char_offset_end", 0)),
        section_label=ns.node.metadata.get("section_label"),
    )
    for ns in node_scores
]
```

**Table name helper** (`retrieval.py` lines 71-72):
```python
def _revision_table_name(revision_id: str) -> str:
    return f"story_chunk_{revision_id.replace('-', '_')}"
```

**Critical note:** Existing tables lack `text_search_tsv` column (created without `hybrid_search=True`). Use raw SQL full-text search merged with vector results (RESEARCH.md Option 3) instead of `PGVectorStore(hybrid_search=True)`. Pre-retrieval boundary filter: `SELECT id, section_label FROM narrative_record WHERE project_id = :project_id AND chronological_order IS NOT NULL AND chronological_order <= :boundary`. Post-retrieval: Python set-membership check on `section_label`.

---

### `services/api/app/services/conversation/prompt.py` (utility, transform)

**Analog:** No direct codebase analog. Closest structural reference is config pattern files. Use RESEARCH.md Patterns 6 and 7 directly.

**Token budget pattern** (RESEARCH.md Pattern 6, tiktoken verified at 0.12.0):
```python
import tiktoken

_enc = tiktoken.get_encoding("cl100k_base")

def _count_tokens(text: str) -> int:
    return len(_enc.encode(text))

def build_history_within_budget(
    messages: list["ConversationMessage"],
    budget: int = 4096,
) -> list[dict]:
    result = []
    used = 0
    for msg in reversed(messages):
        tokens = _count_tokens(msg.content) + 4
        if used + tokens > budget:
            break
        result.append({"role": msg.role, "content": msg.content})
        used += tokens
    return list(reversed(result))
```

**System prompt + graceful ignorance** (RESEARCH.md Pattern 7 — wording is Claude's discretion):
```python
SYSTEM_PROMPT_TEMPLATE = """You are {character_name}. {character_summary}

Stay in character at all times. Speak as {character_name} would speak.
You only know what you have personally experienced up to this point in the story.
If asked about something you have no knowledge of, say so in character — use phrases
like "I'm afraid I don't know of such a thing" or "That is beyond my knowledge" rather
than confabulating or breaking character. Never acknowledge being an AI or a fictional character.

{context_section}"""

EMPTY_CONTEXT_NOTE = (
    "You have no specific recollections relevant to this topic. "
    "Respond with an in-character acknowledgement of ignorance."
)
```

---

### `services/api/app/schemas/conversations.py` (schema)

**Analog:** `services/api/app/schemas/arcs.py` (exact structure)

**CamelModel base** (`arcs.py` lines 1-6, `schemas/projects.py` lines 16-17):
```python
from __future__ import annotations

from pydantic import Field

from app.schemas.projects import CamelModel
```

**Field alias pattern** (`arcs.py` lines 8-55):
```python
class ArcCreateRequest(CamelModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None


class ArcResponse(CamelModel):
    arc_id: str = Field(validation_alias="arcId", serialization_alias="arcId")
    project_id: str = Field(validation_alias="projectId", serialization_alias="projectId")
    name: str
    description: str | None = None
    origin: str
    created_at: str = Field(validation_alias="createdAt", serialization_alias="createdAt")
    updated_at: str = Field(validation_alias="updatedAt", serialization_alias="updatedAt")
    events: list[ArcEventResponse] = Field(default_factory=list)
```

Apply: `SessionCreateRequest`, `SessionResponse`, `SessionListItemResponse`, `MessageSendRequest` following the same alias convention. Add `max_length=2000` on `MessageSendRequest.content` (mirrors `retrieval.py` `max_length=1000`, sized for conversation messages per RESEARCH.md security section).

---

### `services/api/app/db/models.py` (model additions)

**Analog:** Existing `StoryArc` (lines 295-314) + `CuratedRecord` (lines 255-292) patterns in same file.

**TimestampMixin + UUID PK pattern** (`models.py` lines 21-27, 30-34):
```python
class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )

class Project(Base, TimestampMixin):
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
```

**CheckConstraint pattern** (`models.py` lines 81-89):
```python
class SourceDocument(Base, TimestampMixin):
    __table_args__ = (
        CheckConstraint(
            "source_kind in ('pasted_text', 'uploaded_file')",
            name="ck_source_document_source_kind",
        ),
        ...
    )
```

**Relationship with cascade + ordering** (`models.py` lines 47-56):
```python
source_documents: Mapped[list["SourceDocument"]] = relationship(
    back_populates="project",
    cascade="all, delete-orphan",
)
```

**Nullable FK pattern** (`models.py` lines 142-146):
```python
project_revision_id: Mapped[UUID | None] = mapped_column(
    ForeignKey("project_revision.id", ondelete="SET NULL"),
    nullable=True,
)
```

**New models follow RESEARCH.md Pattern 5 exactly** — `ConversationSession(Base, TimestampMixin)` + `ConversationMessage(Base)` with `CheckConstraint("role in ('user', 'assistant')", ...)`.

---

### `services/api/alembic/versions/0004_conversation_tables.py` (migration)

**Analog:** `services/api/alembic/versions/0003_arc_data_foundation.py` (exact style)

**Header + revision chain pattern** (`0003_arc_data_foundation.py` lines 1-15):
```python
"""arc data foundation: add story_arc, story_arc_event tables and chronological_order to narrative_record.

Revision ID: 0003_arc_data_foundation
Revises: 0002_story_indexing
Create Date: 2026-05-07
"""
from __future__ import annotations

import sqlalchemy as sa
import sqlalchemy.dialects.postgresql as pg
from alembic import op

revision = "0003_arc_data_foundation"
down_revision = "0002_story_indexing"
branch_labels = None
depends_on = None
```

**Table creation with UUID PK + FKs + indexes** (`0003_arc_data_foundation.py` lines 32-61):
```python
op.create_table(
    "story_arc",
    sa.Column("id", pg.UUID(as_uuid=True), primary_key=True, nullable=False),
    sa.Column(
        "project_id",
        pg.UUID(as_uuid=True),
        sa.ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
    ),
    sa.Column("name", sa.Text(), nullable=False),
    sa.Column("description", sa.Text(), nullable=True),
    sa.Column("origin", sa.Text(), nullable=False, server_default="extracted"),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    sa.CheckConstraint("origin in ('extracted', 'manual')", name="ck_story_arc_origin"),
)
op.create_index("ix_story_arc_project_id", "story_arc", ["project_id"])
```

**Downgrade pattern** (`0003_arc_data_foundation.py` lines 83-91):
```python
def downgrade() -> None:
    op.drop_table("story_arc_event")
    op.drop_index("ix_story_arc_project_id", table_name="story_arc")
    op.drop_table("story_arc")
    ...
```

Set: `revision = "0004_conversation_tables"`, `down_revision = "0003_arc_data_foundation"`.

---

### `services/api/app/main.py` (router registration)

**Analog:** `services/api/app/main.py` (existing file, lines 9-12, 48-50)

**Import + include pattern** (`main.py` lines 9-12, 48-50):
```python
from app.api.arcs import router as arcs_router
# Add:
from app.api.conversations import router as conversations_router

# ...
app.include_router(arcs_router)
# Add:
app.include_router(conversations_router)
```

---

## Shared Patterns

### Session dependency (sync SQLAlchemy session)
**Source:** `services/api/app/api/arcs.py` lines 34-39
**Apply to:** `conversations.py` router (for non-streaming endpoints)
```python
def get_session() -> Session:
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()
```

### Error handling (domain exceptions → HTTPException)
**Source:** `services/api/app/api/arcs.py` lines 172-193
**Apply to:** `conversations.py` for character-type validation (Pitfall 5), session-not-found checks
```python
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arc not found")
    except ArcEventNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found in project")
    except ArcEventAlreadyMember:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Event is already a member of this arc")
```

### Logging + EmbeddingError-style error handling
**Source:** `services/api/app/api/retrieval.py` lines 33, 138-150
**Apply to:** `conversations.py` streaming endpoint + `retrieval.py` service
```python
import logging
logger = logging.getLogger(__name__)

    except ConversationError as exc:
        logger.warning("Conversation failed for project %s: %s", project_id, exc)
        raise HTTPException(status_code=503, detail=f"Conversation provider unavailable: {exc}") from exc
    except Exception as exc:
        logger.exception("Conversation error for project %s", project_id)
        raise HTTPException(status_code=500, detail="Conversation failed due to an internal error.") from exc
```

### `from __future__ import annotations` header
**Source:** Every Python file in `services/api/app/`
**Apply to:** All new files — required for forward references in type annotations.

### Provider safety validation
**Source:** `services/api/app/services/indexing/config.py` lines 30-39
**Apply to:** `conversation/config.py` — same `model_validator(mode="after")` guard for paid providers.

### `session.flush()` before `session.commit()`
**Source:** `services/api/app/repositories/arcs.py` lines 53-56
**Apply to:** `repositories/conversations.py` — flush to get DB-generated values before commit.

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `services/api/app/services/conversation/prompt.py` | utility | transform | No prompt construction or LLM message assembly exists anywhere in codebase |

---

## Critical Implementation Notes for Planner

1. **Sync DB in async generator:** All SQLAlchemy operations (load session, append user message, retrieval) MUST happen before `EventSourceResponse(generate())` is returned. The post-stream assistant message append needs a fresh `get_db_session()` call inside the generator, not the request-scoped session. See `retrieval.py` Pitfall 1.

2. **Hybrid search re-indexing not needed:** Existing `story_chunk_*` tables lack `text_search_tsv`. Use raw SQL `to_tsquery` merged with LlamaIndex vector results (Option 3 from RESEARCH.md Critical Finding). The merge can be a simple Python union + sort-by-score.

3. **character_record_id FK target:** RESEARCH.md Open Question 1 recommends using `curated_record.id` (not `narrative_record.id`) since Phase 14 UI navigates by curated record IDs. Planner should resolve this before implementing the model.

4. **Boundary NULL handling:** `WHERE chronological_order IS NOT NULL AND chronological_order <= :boundary` — see RESEARCH.md Pitfall 2. NULL events are excluded from context.

5. **`__init__.py` required:** New `services/api/app/services/conversation/` is a package — needs `__init__.py`. Check if `tests/services/__init__.py` already exists before adding test init files.

---

## Metadata

**Analog search scope:** `services/api/app/api/`, `services/api/app/repositories/`, `services/api/app/services/`, `services/api/app/db/`, `services/api/app/schemas/`, `services/api/alembic/versions/`, `services/api/tests/`
**Files scanned:** 15 source files read directly
**Pattern extraction date:** 2026-05-22
