from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from app.db.models import SourceDocument


@dataclass(slots=True)
class NormalizedDocument:
    text: str
    media_type: str
    metadata: dict[str, str] = field(default_factory=dict)


class NormalizationError(Exception):
    def __init__(self, summary: str, *, detail: str | None = None) -> None:
        super().__init__(summary)
        self.summary = summary
        self.detail = detail


class NormalizationAdapter(Protocol):
    name: str

    def supports(self, source_document: SourceDocument) -> bool: ...

    def normalize(self, source_document: SourceDocument) -> NormalizedDocument: ...


def source_suffix(source_document: SourceDocument) -> str:
    filename = source_document.original_filename or source_document.stored_path or ""
    return Path(filename).suffix.lower()
