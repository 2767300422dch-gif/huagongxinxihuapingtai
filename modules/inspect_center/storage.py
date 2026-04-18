from __future__ import annotations

import hashlib
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from core.paths import runtime_upload_dir


REPORT_UPLOAD_ROOT = runtime_upload_dir("inspect") / "reports"


def _hash_file(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as file:
        while True:
            chunk = file.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def persist_report_file(upload) -> dict:
    REPORT_UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
    suffix = Path(upload.filename or "").suffix
    file_code = f"INSFILE_{uuid4().hex[:20].upper()}"
    stored_name = f"{file_code}{suffix.lower()}"
    month_dir = REPORT_UPLOAD_ROOT / datetime.now().strftime("%Y%m")
    month_dir.mkdir(parents=True, exist_ok=True)
    storage_path = month_dir / stored_name
    upload.save(storage_path)

    return {
        "file_code": file_code,
        "storage_path": str(storage_path),
        "stored_name": stored_name,
        "original_name": upload.filename or stored_name,
        "extension_name": suffix.lower().lstrip("."),
        "mime_type": getattr(upload, "mimetype", None),
        "size_bytes": storage_path.stat().st_size,
        "checksum_sha256": _hash_file(storage_path),
    }


def remove_stored_file(storage_path: str | Path | None) -> None:
    if not storage_path:
        return
    target = Path(storage_path)
    if target.exists() and target.is_file():
        target.unlink()
