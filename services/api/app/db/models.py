from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Integer, Numeric, Text, UniqueConstraint
from sqlalchemy import JSON as JSONType
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class Project(Base, TimestampMixin):
    __tablename__ = "project"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text)
    overview_route: Mapped[str] = mapped_column(Text)
    active_revision_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(
            "project_revision.id",
            ondelete="SET NULL",
            use_alter=True,
            name="fk_project_active_revision_id",
        ),
        nullable=True,
    )

    source_documents: Mapped[list["SourceDocument"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    revisions: Mapped[list["ProjectRevision"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ProjectRevision.revision_number",
        foreign_keys="ProjectRevision.project_id",
    )
    active_revision: Mapped["ProjectRevision | None"] = relationship(
        foreign_keys=[active_revision_id],
    )
    narrative_records: Mapped[list["NarrativeRecord"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    story_arcs: Mapped[list["StoryArc"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    processing_runs: Mapped[list["ProcessingRun"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="desc(ProcessingRun.created_at)",
    )
    curated_records: Mapped[list["CuratedRecord"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    conversation_sessions: Mapped[list["ConversationSession"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )


class SourceDocument(Base, TimestampMixin):
    __tablename__ = "source_document"
    __table_args__ = (
        CheckConstraint(
            "source_kind in ('pasted_text', 'uploaded_file')",
            name="ck_source_document_source_kind",
        ),
        CheckConstraint(
            "source_status in ('draft', 'saved')",
            name="ck_source_document_source_status",
        ),
        UniqueConstraint("project_id", name="uq_source_document_project_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    source_kind: Mapped[str] = mapped_column(Text)
    source_status: Mapped[str] = mapped_column(Text, default="saved")
    story_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    original_filename: Mapped[str | None] = mapped_column(Text, nullable=True)
    mime_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    byte_size: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    stored_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    storage_provider: Mapped[str | None] = mapped_column(Text, nullable=True)
    checksum_sha256: Mapped[str | None] = mapped_column(Text, nullable=True)

    project: Mapped[Project] = relationship(back_populates="source_documents")
    source_spans: Mapped[list["SourceSpan"]] = relationship(
        back_populates="source_document",
        cascade="all, delete-orphan",
    )


class ProjectRevision(Base):
    __tablename__ = "project_revision"
    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "revision_number",
            name="uq_project_revision_project_revision_number",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    revision_number: Mapped[int] = mapped_column(Integer)
    change_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    embedding_provider: Mapped[str | None] = mapped_column(nullable=True)
    embedding_dimensions: Mapped[int | None] = mapped_column(nullable=True)

    project: Mapped[Project] = relationship(
        back_populates="revisions",
        foreign_keys=[project_id],
    )
    narrative_records: Mapped[list["NarrativeRecord"]] = relationship(
        back_populates="project_revision",
    )


class NarrativeRecord(Base, TimestampMixin):
    __tablename__ = "narrative_record"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    project_revision_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("project_revision.id", ondelete="SET NULL"),
        nullable=True,
    )
    record_type: Mapped[str] = mapped_column(Text)
    canonical_name: Mapped[str] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    attributes_json: Mapped[dict[str, Any]] = mapped_column(JSONType, default=dict)
    chronological_order: Mapped[int | None] = mapped_column(Integer, nullable=True)

    project: Mapped[Project] = relationship(back_populates="narrative_records")
    project_revision: Mapped[ProjectRevision | None] = relationship(
        back_populates="narrative_records",
    )
    evidence_links: Mapped[list["EvidenceLink"]] = relationship(
        back_populates="narrative_record",
        cascade="all, delete-orphan",
    )
    curated_records: Mapped[list["CuratedRecord"]] = relationship(
        back_populates="source_record",
        foreign_keys="CuratedRecord.source_record_id",
    )


class ProcessingRun(Base, TimestampMixin):
    __tablename__ = "processing_run"
    __table_args__ = (
        CheckConstraint(
            "run_kind in ('initial', 'rerun')",
            name="ck_processing_run_run_kind",
        ),
        CheckConstraint(
            "stage in ('queued', 'normalizing', 'indexing', 'extracting', 'completed', 'failed')",
            name="ck_processing_run_stage",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    run_kind: Mapped[str] = mapped_column(Text)
    stage: Mapped[str] = mapped_column(Text, default="queued")
    source_kind: Mapped[str] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    failed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_detail: Mapped[str | None] = mapped_column(Text, nullable=True)

    project: Mapped[Project] = relationship(back_populates="processing_runs")


class SourceSpan(Base):
    __tablename__ = "source_span"
    __table_args__ = (
        CheckConstraint(
            "start_offset >= 0",
            name="ck_source_span_start_offset_non_negative",
        ),
        CheckConstraint(
            "end_offset > start_offset",
            name="ck_source_span_end_offset_gt_start_offset",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    source_document_id: Mapped[UUID] = mapped_column(
        ForeignKey("source_document.id", ondelete="CASCADE"),
    )
    start_offset: Mapped[int] = mapped_column(Integer)
    end_offset: Mapped[int] = mapped_column(Integer)
    excerpt_text: Mapped[str] = mapped_column(Text)
    chapter_label: Mapped[str | None] = mapped_column(Text, nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bounding_box_json: Mapped[dict[str, Any] | None] = mapped_column(JSONType, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    source_document: Mapped[SourceDocument] = relationship(back_populates="source_spans")
    evidence_links: Mapped[list["EvidenceLink"]] = relationship(
        back_populates="source_span",
        cascade="all, delete-orphan",
    )


class EvidenceLink(Base):
    __tablename__ = "evidence_link"
    __table_args__ = (
        CheckConstraint(
            "relationship_type in ('supports', 'contradicts', 'mentions')",
            name="ck_evidence_link_relationship_type",
        ),
        UniqueConstraint(
            "narrative_record_id",
            "source_span_id",
            "relationship_type",
            name="uq_evidence_link_record_span_relationship",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    narrative_record_id: Mapped[UUID] = mapped_column(
        ForeignKey("narrative_record.id", ondelete="CASCADE"),
    )
    source_span_id: Mapped[UUID] = mapped_column(ForeignKey("source_span.id", ondelete="CASCADE"))
    relationship_type: Mapped[str] = mapped_column(Text, default="supports")
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    narrative_record: Mapped[NarrativeRecord] = relationship(back_populates="evidence_links")
    source_span: Mapped[SourceSpan] = relationship(back_populates="evidence_links")


class CuratedRecord(Base, TimestampMixin):
    __tablename__ = "curated_record"
    __table_args__ = (
        CheckConstraint(
            "status in ('active', 'merged')",
            name="ck_curated_record_status",
        ),
        UniqueConstraint(
            "source_record_id",
            "status",
            name="uq_curated_record_source_record_status",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    source_record_id: Mapped[UUID] = mapped_column(
        ForeignKey("narrative_record.id", ondelete="CASCADE"),
    )
    record_type: Mapped[str] = mapped_column(Text)
    canonical_name: Mapped[str] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    attributes_json: Mapped[dict[str, Any]] = mapped_column(JSONType, default=dict)
    status: Mapped[str] = mapped_column(Text, default="active")
    merged_into_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("curated_record.id", ondelete="SET NULL"),
        nullable=True,
    )

    project: Mapped[Project] = relationship(back_populates="curated_records")
    source_record: Mapped[NarrativeRecord] = relationship(
        back_populates="curated_records",
        foreign_keys=[source_record_id],
    )
    merged_into: Mapped["CuratedRecord | None"] = relationship(
        foreign_keys=[merged_into_id],
        remote_side=[id],
    )


class StoryArc(Base, TimestampMixin):
    __tablename__ = "story_arc"
    __table_args__ = (
        CheckConstraint(
            "origin in ('extracted', 'manual')",
            name="ck_story_arc_origin",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    origin: Mapped[str] = mapped_column(Text, default="extracted")

    project: Mapped["Project"] = relationship(back_populates="story_arcs")
    arc_events: Mapped[list["StoryArcEvent"]] = relationship(
        back_populates="arc",
        cascade="all, delete-orphan",
    )


class StoryArcEvent(Base):
    __tablename__ = "story_arc_event"

    arc_id: Mapped[UUID] = mapped_column(
        ForeignKey("story_arc.id", ondelete="CASCADE"), primary_key=True
    )
    event_id: Mapped[UUID] = mapped_column(
        ForeignKey("narrative_record.id", ondelete="CASCADE"), primary_key=True
    )

    arc: Mapped["StoryArc"] = relationship(back_populates="arc_events")
    event: Mapped["NarrativeRecord"] = relationship()


class ConversationSession(Base, TimestampMixin):
    __tablename__ = "conversation_session"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    character_record_id: Mapped[UUID] = mapped_column(
        ForeignKey("curated_record.id", ondelete="CASCADE")
    )
    chronological_boundary: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)

    project: Mapped["Project"] = relationship(back_populates="conversation_sessions")
    character: Mapped["CuratedRecord"] = relationship()
    messages: Mapped[list["ConversationMessage"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.created_at",
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_message"
    __table_args__ = (
        CheckConstraint(
            "role in ('user', 'assistant')",
            name="ck_conversation_message_role",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    session_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversation_session.id", ondelete="CASCADE")
    )
    role: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    session: Mapped["ConversationSession"] = relationship(back_populates="messages")
