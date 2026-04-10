from __future__ import annotations

import re
from pathlib import Path
from zipfile import ZipFile

from app.db.models import SourceDocument
from app.services.normalization.base import (
    NormalizationAdapter,
    NormalizationError,
    NormalizedDocument,
    source_suffix,
)

_TAG_PATTERN = re.compile(r"<[^>]+>")
_WHITESPACE_PATTERN = re.compile(r"\s+")


def _collapse_whitespace(value: str) -> str:
    return _WHITESPACE_PATTERN.sub(" ", value).strip()


class EpubNormalizationAdapter(NormalizationAdapter):
    name = "epub"

    def supports(self, source_document: SourceDocument) -> bool:
        return source_suffix(source_document) == ".epub"

    def normalize(self, source_document: SourceDocument) -> NormalizedDocument:
        if not source_document.stored_path:
            raise NormalizationError("Normalization failed because the upload is unavailable.")

        try:
            with ZipFile(Path(source_document.stored_path)) as archive:
                parts: list[str] = []
                for name in sorted(archive.namelist()):
                    if name.lower().endswith((".xhtml", ".html", ".htm")):
                        parts.append(archive.read(name).decode("utf-8", errors="ignore"))
        except OSError as exc:
            raise NormalizationError(
                "Normalization failed because the EPUB file could not be opened.",
                detail=str(exc),
            ) from exc

        text = _collapse_whitespace(" ".join(_TAG_PATTERN.sub(" ", part) for part in parts))
        if not text:
            raise NormalizationError(
                "Normalization failed because no readable chapter content was found in the EPUB."
            )

        return NormalizedDocument(
            text=text,
            media_type="application/epub+zip",
            metadata={"adapter": self.name},
        )
