from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4


_FILENAME_CLEANER = re.compile(r"[^A-Za-z0-9._-]+")


@dataclass(slots=True)
class StoredUpload:
    original_filename: str
    mime_type: str | None
    byte_size: int
    stored_path: str
    storage_provider: str
    checksum_sha256: str


def _uploads_root() -> Path:
    configured = os.environ.get("STORYTELLER_UPLOAD_DIR")
    if configured:
        root = Path(configured)
    else:
        root = Path(__file__).resolve().parents[2] / ".data" / "uploads"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _safe_name(filename: str) -> str:
    cleaned = _FILENAME_CLEANER.sub("-", filename).strip("-")
    return cleaned or "upload.bin"


def store_upload(*, filename: str, content_type: str | None, data: bytes) -> StoredUpload:
    safe_name = _safe_name(filename)
    storage_name = f"{uuid4()}-{safe_name}"
    target = _uploads_root() / storage_name
    target.write_bytes(data)

    return StoredUpload(
        original_filename=filename,
        mime_type=content_type,
        byte_size=len(data),
        stored_path=str(target),
        storage_provider="local",
        checksum_sha256=hashlib.sha256(data).hexdigest(),
    )
