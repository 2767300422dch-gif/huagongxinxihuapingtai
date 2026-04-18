import shutil
from pathlib import Path

from .config import get_settings


def ensure_runtime_layout() -> dict[str, Path]:
    settings = get_settings()
    layout = {
        "runtime": settings.runtime_dir,
        "uploads": settings.runtime_upload_dir,
        "state": settings.runtime_state_dir,
        "exports": settings.runtime_export_dir,
        "logs": settings.runtime_log_dir,
    }
    for path in layout.values():
        path.mkdir(parents=True, exist_ok=True)
    return layout


def runtime_upload_dir(module_name: str | None = None) -> Path:
    root = ensure_runtime_layout()["uploads"]
    if not module_name:
        return root
    target = root / module_name
    target.mkdir(parents=True, exist_ok=True)
    return target


def runtime_state_dir(module_name: str | None = None) -> Path:
    root = ensure_runtime_layout()["state"]
    if not module_name:
        return root
    target = root / module_name
    target.mkdir(parents=True, exist_ok=True)
    return target


def runtime_export_dir(module_name: str | None = None) -> Path:
    root = ensure_runtime_layout()["exports"]
    if not module_name:
        return root
    target = root / module_name
    target.mkdir(parents=True, exist_ok=True)
    return target


def runtime_log_dir(module_name: str | None = None) -> Path:
    root = ensure_runtime_layout()["logs"]
    if not module_name:
        return root
    target = root / module_name
    target.mkdir(parents=True, exist_ok=True)
    return target


def copy_legacy_tree_once(legacy_dir: Path, target_dir: Path) -> None:
    if not legacy_dir.exists() or not legacy_dir.is_dir():
        return

    target_dir.mkdir(parents=True, exist_ok=True)
    if any(target_dir.iterdir()):
        return

    shutil.copytree(legacy_dir, target_dir, dirs_exist_ok=True)


def copy_legacy_file_once(legacy_file: Path, target_file: Path) -> None:
    if not legacy_file.exists() or not legacy_file.is_file():
        return
    if target_file.exists():
        return
    target_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(legacy_file, target_file)
