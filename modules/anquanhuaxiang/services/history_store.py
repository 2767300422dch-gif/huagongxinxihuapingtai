import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from core.auth import get_current_user
from core.config import get_settings
from core.db import execute, query_all, query_one
from core.paths import runtime_upload_dir


_HISTORY_SCHEMA_READY = False


def _to_text(value) -> str:
    return str(value).strip() if value is not None else ""


def _current_user() -> dict:
    return get_current_user() or {}


def _current_user_id() -> int | None:
    user_id = _current_user().get("id")
    try:
        return int(user_id) if user_id else None
    except (TypeError, ValueError):
        return None


def _current_user_name() -> str:
    current_user = _current_user()
    return (
        _to_text(current_user.get("display_name"))
        or _to_text(current_user.get("mobile"))
        or _to_text(current_user.get("user_code"))
        or "未知用户"
    )


def ensure_history_schema() -> None:
    global _HISTORY_SCHEMA_READY
    if _HISTORY_SCHEMA_READY:
        return

    execute(
        """
        CREATE TABLE IF NOT EXISTS portrait_import_histories (
          id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
          sys_user_id BIGINT UNSIGNED NOT NULL,
          user_display_name VARCHAR(100) NOT NULL,
          source_filename VARCHAR(255) NOT NULL,
          storage_rel_path VARCHAR(500) NULL,
          company_count INT NOT NULL DEFAULT 0,
          row_count INT NOT NULL DEFAULT 0,
          mapped_cells INT NOT NULL DEFAULT 0,
          source_file_size BIGINT UNSIGNED NOT NULL DEFAULT 0,
          summary_json LONGTEXT NULL,
          snapshot_json LONGTEXT NULL,
          created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
          KEY idx_portrait_import_histories_user (sys_user_id, created_at),
          KEY idx_portrait_import_histories_created (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )
    _HISTORY_SCHEMA_READY = True


def _history_upload_root() -> Path:
    root = runtime_upload_dir("portrait") / "imports"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _history_file_suffix(filename: str) -> str:
    suffix = Path(_to_text(filename)).suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        return suffix
    return ".bin"


def _store_import_file(source_filename: str, upload_bytes: bytes) -> str:
    user_id = _current_user_id()
    if not user_id:
        raise ValueError("current platform user is required")

    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    storage_name = f"{now}_{uuid4().hex[:8]}{_history_file_suffix(source_filename)}"
    rel_path = Path("portrait") / "imports" / f"user_{user_id}" / storage_name
    abs_path = get_settings().runtime_upload_dir / rel_path
    abs_path.parent.mkdir(parents=True, exist_ok=True)
    abs_path.write_bytes(upload_bytes)
    return rel_path.as_posix()


def _json_loads(raw_value: str | None):
    text = _to_text(raw_value)
    if not text:
        return {}
    try:
        return json.loads(text)
    except Exception:
        return {}


def _parse_history_row(row: dict, include_snapshot: bool = False) -> dict:
    parsed = dict(row)
    summary = _json_loads(parsed.get("summary_json"))
    parsed["summary"] = summary if isinstance(summary, dict) else {}

    detail_rows = parsed["summary"].get("details", [])
    company_preview = []
    if isinstance(detail_rows, list):
        for detail in detail_rows[:3]:
            if not isinstance(detail, dict):
                continue
            company_name = _to_text(detail.get("company")) or _to_text(detail.get("sheet"))
            if company_name:
                company_preview.append(company_name)
    parsed["company_preview"] = company_preview
    parsed["company_preview_more"] = max(0, len(detail_rows) - len(company_preview)) if isinstance(detail_rows, list) else 0

    rel_path = _to_text(parsed.get("storage_rel_path"))
    parsed["storage_path"] = (get_settings().runtime_upload_dir / rel_path).resolve() if rel_path else None

    if include_snapshot:
        snapshot = _json_loads(parsed.get("snapshot_json"))
        parsed["snapshot"] = snapshot if isinstance(snapshot, dict) else {}
    else:
        parsed["snapshot"] = None

    return parsed


def create_import_history(source_filename: str, upload_bytes: bytes, state_snapshot: dict, summary: dict) -> int:
    ensure_history_schema()

    user_id = _current_user_id()
    if not user_id:
        raise ValueError("current platform user is required")

    storage_rel_path = ""
    source_file_size = len(upload_bytes or b"")
    if upload_bytes:
        storage_rel_path = _store_import_file(source_filename, upload_bytes)

    _, history_id = execute(
        """
        INSERT INTO portrait_import_histories (
          sys_user_id,
          user_display_name,
          source_filename,
          storage_rel_path,
          company_count,
          row_count,
          mapped_cells,
          source_file_size,
          summary_json,
          snapshot_json
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            user_id,
            _current_user_name(),
            _to_text(source_filename) or "portrait_import.xlsx",
            storage_rel_path or None,
            int(summary.get("company_count", 0) or 0),
            int(summary.get("row_count", 0) or 0),
            int(summary.get("mapped_cells", 0) or 0),
            source_file_size,
            json.dumps(summary, ensure_ascii=False),
            json.dumps(state_snapshot, ensure_ascii=False),
        ),
    )
    return int(history_id)


def list_import_histories(limit: int = 50) -> list[dict]:
    ensure_history_schema()

    user_id = _current_user_id()
    if not user_id:
        return []

    rows = query_all(
        """
        SELECT
          id,
          sys_user_id,
          user_display_name,
          source_filename,
          storage_rel_path,
          company_count,
          row_count,
          mapped_cells,
          source_file_size,
          summary_json,
          created_at
        FROM portrait_import_histories
        WHERE sys_user_id = %s
        ORDER BY id DESC
        LIMIT %s
        """,
        (user_id, int(limit)),
    )
    return [_parse_history_row(row, include_snapshot=False) for row in rows]


def get_import_history(history_id: int) -> dict | None:
    ensure_history_schema()

    user_id = _current_user_id()
    if not user_id:
        return None

    row = query_one(
        """
        SELECT
          id,
          sys_user_id,
          user_display_name,
          source_filename,
          storage_rel_path,
          company_count,
          row_count,
          mapped_cells,
          source_file_size,
          summary_json,
          snapshot_json,
          created_at
        FROM portrait_import_histories
        WHERE id = %s
          AND sys_user_id = %s
        LIMIT 1
        """,
        (int(history_id), user_id),
    )
    if not row:
        return None
    return _parse_history_row(row, include_snapshot=True)


def delete_import_history(history_id: int) -> bool:
    ensure_history_schema()

    user_id = _current_user_id()
    if not user_id:
        return False

    row = query_one(
        """
        SELECT id, storage_rel_path
        FROM portrait_import_histories
        WHERE id = %s
          AND sys_user_id = %s
        LIMIT 1
        """,
        (int(history_id), user_id),
    )
    if not row:
        return False

    storage_rel_path = _to_text(row.get("storage_rel_path"))
    affected_rows, _ = execute(
        """
        DELETE FROM portrait_import_histories
        WHERE id = %s
          AND sys_user_id = %s
        LIMIT 1
        """,
        (int(history_id), user_id),
    )
    if affected_rows <= 0:
        return False

    if storage_rel_path:
        ref_row = query_one(
            """
            SELECT COUNT(*) AS ref_count
            FROM portrait_import_histories
            WHERE storage_rel_path = %s
            """,
            (storage_rel_path,),
        )
        ref_count = int((ref_row or {}).get("ref_count", 0) or 0)
        if ref_count <= 0:
            storage_path = (get_settings().runtime_upload_dir / storage_rel_path).resolve()
            if storage_path.exists() and storage_path.is_file():
                storage_path.unlink()

    return True
