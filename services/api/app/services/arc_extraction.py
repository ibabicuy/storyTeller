from __future__ import annotations

import json
import logging
import os
import urllib.request
from dataclasses import dataclass, field
from uuid import UUID, uuid4

from pydantic import BaseModel, field_validator
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.models import NarrativeRecord, StoryArc, StoryArcEvent

logger = logging.getLogger(__name__)

MAX_ARCS = 100  # DoS guard: reject LLM response with more than 100 arcs


@dataclass
class ArcResult:
    name: str
    description: str
    event_ids: list[UUID]
    chronological_order_map: dict[UUID, int] = field(default_factory=dict)


def get_arc_extraction_strategy() -> str:
    """Return 'llm' when STORYTELLER_ARC_EXTRACTION=llm, else 'heuristic'."""
    return os.getenv("STORYTELLER_ARC_EXTRACTION", "heuristic")


class HeuristicArcGrouper:
    """Default grouper — no external dependencies. Groups events by fixed window."""

    WINDOW = 5  # events per arc (minimum 3)

    def group(self, events: list[NarrativeRecord]) -> list[ArcResult]:
        if not events:
            return []

        # Assign chronological_order = insertion index (1-based, never NULL)
        chrono_map: dict[UUID, int] = {e.id: i + 1 for i, e in enumerate(events)}

        # Fixed-window grouping; last group absorbs remainder if < 3 events
        arcs: list[ArcResult] = []
        window = self.WINDOW
        i = 0
        arc_num = 1
        while i < len(events):
            chunk = events[i : i + window]
            # If remaining events after this chunk < 3, absorb them into this chunk
            remaining = len(events) - (i + window)
            if 0 < remaining < 3:
                chunk = events[i:]
            arc_name = f"Arc {arc_num}"
            # Try to derive name from first event's canonical_name
            if chunk[0].canonical_name:
                arc_name = f"Arc {arc_num}: {chunk[0].canonical_name[:50]}"
            arcs.append(
                ArcResult(
                    name=arc_name,
                    description=f"Events {i + 1}–{i + len(chunk)} of the story.",
                    event_ids=[e.id for e in chunk],
                    chronological_order_map={e.id: chrono_map[e.id] for e in chunk},
                )
            )
            arc_num += 1
            i += len(chunk)
            if 0 < remaining < 3:
                break  # absorbed remaining into last chunk
        return arcs


# ---------------------------------------------------------------------------
# Pydantic models for LLM response validation (DoS guard)
# ---------------------------------------------------------------------------


class _LLMArcItem(BaseModel):
    name: str
    description: str
    event_names: list[str]
    chronological_order_map: dict[str, int]

    @field_validator("name")
    @classmethod
    def name_max_length(cls, v: str) -> str:
        if len(v) > 200:
            raise ValueError("arc name exceeds 200 characters")
        return v

    @field_validator("description")
    @classmethod
    def description_max_length(cls, v: str) -> str:
        if len(v) > 1000:
            raise ValueError("arc description exceeds 1000 characters")
        return v


class _LLMArcResponse(BaseModel):
    arcs: list[_LLMArcItem]

    @field_validator("arcs")
    @classmethod
    def max_arc_count(cls, v: list) -> list:
        if len(v) > MAX_ARCS:
            raise ValueError(f"LLM returned {len(v)} arcs; maximum is {MAX_ARCS}")
        return v


class LLMArcGrouper:
    """LLM-backed grouper — only used when STORYTELLER_ARC_EXTRACTION=llm."""

    def __init__(self) -> None:
        self._base_url = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434")
        self._model = os.getenv("STORYTELLER_MODEL", "llama3.2")

    def group(self, events: list[NarrativeRecord]) -> list[ArcResult]:
        if not events:
            return []

        event_list = "\n".join(
            f'{i + 1}. [{e.canonical_name}]: {(e.summary or "")[:300]}'
            for i, e in enumerate(events)
        )
        prompt = (
            "You are a story analyst. Given the following list of story events, "
            "group them into narrative arcs. "
            "Rules: Group events into arcs of at least 3 events each. "
            "Do not create one arc per chapter. "
            "Return a JSON object with this exact schema:\n"
            '{"arcs": [{"name": "...", "description": "...", '
            '"event_names": ["event name 1", ...], '
            '"chronological_order_map": {"event name": integer, ...}}]}\n\n'
            f"Events:\n{event_list}"
        )

        payload = json.dumps(
            {
                "model": self._model,
                "prompt": prompt,
                "stream": False,
                "format": "json",
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            url=f"{self._base_url.rstrip('/')}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as resp:  # noqa: S310
            raw = json.loads(resp.read())

        response_text = raw.get("response", "{}")
        parsed = _LLMArcResponse.model_validate_json(response_text)

        # Build name → event mapping
        name_to_event: dict[str, NarrativeRecord] = {
            e.canonical_name: e for e in events
        }
        # Fallback chronological_order: insertion index if LLM map is incomplete
        insertion_order: dict[UUID, int] = {e.id: i + 1 for i, e in enumerate(events)}

        results: list[ArcResult] = []
        for arc_item in parsed.arcs:
            matched_events = [
                name_to_event[n] for n in arc_item.event_names if n in name_to_event
            ]
            if not matched_events:
                continue
            chrono_map: dict[UUID, int] = {}
            for e in matched_events:
                llm_val = arc_item.chronological_order_map.get(e.canonical_name)
                chrono_map[e.id] = (
                    int(llm_val) if llm_val is not None else insertion_order[e.id]
                )
            results.append(
                ArcResult(
                    name=arc_item.name,
                    description=arc_item.description,
                    event_ids=[e.id for e in matched_events],
                    chronological_order_map=chrono_map,
                )
            )
        return results


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def extract_and_persist_arcs(
    session: Session,
    *,
    project_id: UUID,
    revision_id: UUID,
) -> None:
    """Extract narrative arcs and persist to story_arc + story_arc_event.

    Re-extraction safety: deletes only origin='extracted' arcs.
    origin='manual' arcs are never deleted.
    Non-fatal: caller (pipeline) must wrap in try/except.
    """
    # 1. Delete previously extracted arcs for this project (NOT manual arcs)
    session.execute(
        delete(StoryArc)
        .where(StoryArc.project_id == project_id)
        .where(StoryArc.origin == "extracted")
    )
    session.flush()

    # 2. Load events for this revision in creation order
    events: list[NarrativeRecord] = list(
        session.execute(
            select(NarrativeRecord)
            .where(NarrativeRecord.project_revision_id == revision_id)
            .where(NarrativeRecord.record_type == "event")
            .order_by(NarrativeRecord.created_at.asc())
        )
        .scalars()
        .all()
    )

    if not events:
        logger.info(
            "No events found for revision %s; skipping arc extraction.", revision_id
        )
        return

    # 3. Select grouper strategy
    strategy = get_arc_extraction_strategy()
    grouper: HeuristicArcGrouper | LLMArcGrouper = (
        LLMArcGrouper() if strategy == "llm" else HeuristicArcGrouper()
    )
    arc_results: list[ArcResult] = grouper.group(events)

    # 4. Update chronological_order on all events first (ensures no NULL after processing)
    # Collect all mappings across all arcs; last-write-wins for events in multiple arcs
    all_chrono: dict[UUID, int] = {}
    for arc_result in arc_results:
        all_chrono.update(arc_result.chronological_order_map)
    # Fallback: any event not covered by any arc gets insertion-order index
    for i, event in enumerate(events):
        if event.id not in all_chrono:
            all_chrono[event.id] = i + 1
    for event in events:
        event.chronological_order = all_chrono[event.id]
    session.flush()

    # 5. Insert StoryArc + StoryArcEvent rows
    for arc_result in arc_results:
        arc = StoryArc(
            id=uuid4(),
            project_id=project_id,
            name=arc_result.name,
            description=arc_result.description,
            origin="extracted",
        )
        session.add(arc)
        session.flush()  # get arc.id before inserting events
        for event_id in arc_result.event_ids:
            session.add(StoryArcEvent(arc_id=arc.id, event_id=event_id))
    session.flush()

    logger.info(
        "Arc extraction complete: %d arcs, %d events for revision %s.",
        len(arc_results),
        len(events),
        revision_id,
    )
