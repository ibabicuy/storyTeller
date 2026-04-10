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


class DoclingNormalizationAdapter(NormalizationAdapter):
    name = "docling"

    def supports(self, source_document: SourceDocument) -> bool:
        return source_suffix(source_document) in {".pdf", ".docx"}

    def normalize(self, source_document: SourceDocument) -> NormalizedDocument:
        if not source_document.stored_path:
            raise NormalizationError("Normalization failed because the upload is unavailable.")

        suffix = source_suffix(source_document)
        path = Path(source_document.stored_path)
        if suffix == ".docx":
            text = self._normalize_docx(path)
            media_type = (
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        else:
            text = self._normalize_pdf(path)
            media_type = "application/pdf"

        if not text:
            raise NormalizationError(
                "Normalization failed because no readable text was found in the uploaded document."
            )

        return NormalizedDocument(
            text=text,
            media_type=media_type,
            metadata={"adapter": self.name, "format": suffix.lstrip(".")},
        )

    def _normalize_docx(self, path: Path) -> str:
        try:
            with ZipFile(path) as archive:
                xml = archive.read("word/document.xml").decode("utf-8")
        except KeyError as exc:
            raise NormalizationError(
                "Normalization failed because the DOCX document structure is invalid.",
                detail=str(exc),
            ) from exc
        except OSError as exc:
            raise NormalizationError(
                "Normalization failed because the DOCX file could not be opened.",
                detail=str(exc),
            ) from exc

        return _collapse_whitespace(_TAG_PATTERN.sub(" ", xml))

    def _normalize_pdf(self, path: Path) -> str:
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise NormalizationError(
                "Normalization failed because the PDF file could not be opened.",
                detail=str(exc),
            ) from exc

        decoded = raw.decode("latin-1", errors="ignore")
        return _collapse_whitespace(decoded.replace("\x00", " "))
