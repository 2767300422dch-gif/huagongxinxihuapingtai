from pathlib import Path

from core.paths import copy_legacy_tree_once, runtime_upload_dir


MODULE_DIR = Path(__file__).resolve().parent
LEGACY_UPLOAD_DIR = MODULE_DIR / "uploads"
UPLOAD_DIR = runtime_upload_dir("risk_report")


copy_legacy_tree_once(LEGACY_UPLOAD_DIR, UPLOAD_DIR)


def ensure_report_upload_dir(report_id: int) -> Path:
    report_dir = UPLOAD_DIR / f"report_{report_id}"
    report_dir.mkdir(parents=True, exist_ok=True)
    return report_dir


def resolve_upload_path(relative_path: str) -> Path:
    return (UPLOAD_DIR / relative_path).resolve()
