from __future__ import annotations

from pathlib import Path

from app.db.models import SourceDocument
from app.services.normalization.base import (
    NormalizationAdapter,
    NormalizationError,
    NormalizedDocument,
    source_suffix,
)


class TextNormalizationAdapter(NormalizationAdapter):
    name = "text"

    def supports(self, source_document: SourceDocument) -> bool:
        if source_document.source_kind == "pasted_text":
            return True
        return source_suffix(source_document) == ".txt"

    def normalize(self, source_document: SourceDocument) -> NormalizedDocument:
        if source_document.source_kind == "pasted_text":
            text = (source_document.story_text or "").strip()
        else:
            if not source_document.stored_path:
                raise NormalizationError("Normalization failed because the upload is unavailable.")
            text = self._decode_text_file(Path(source_document.stored_path))

        if not text:
            raise NormalizationError("Normalization failed because the text source was empty.")

        return NormalizedDocument(
            text=text,
            media_type="text/plain",
            metadata={"adapter": self.name},
        )

    def _decode_text_file(self, path: Path) -> str:
        data = path.read_bytes()
        for encoding in ("utf-8", "utf-16", "latin-1"):
            try:
                decoded = data.decode(encoding).strip()
            except UnicodeDecodeError:
                continue
            if decoded:
                return decoded
        raise NormalizationError("Normalization failed because the text file could not be decoded.")
