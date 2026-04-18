import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pymysql


PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    project_root: Path
    app_host: str
    app_port: int
    secret_key: str
    runtime_dir: Path
    runtime_upload_dir: Path
    runtime_state_dir: Path
    runtime_export_dir: Path
    runtime_log_dir: Path
    platform_db_config: dict


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    runtime_dir = PROJECT_ROOT / "runtime"
    return Settings(
        project_root=PROJECT_ROOT,
        app_host=os.getenv("APP_HOST", "0.0.0.0"),
        app_port=int(os.getenv("APP_PORT", "5080")),
        secret_key=os.getenv("MAIN_APP_SECRET_KEY", "huagong_platform_secret_key"),
        runtime_dir=runtime_dir,
        runtime_upload_dir=runtime_dir / "uploads",
        runtime_state_dir=runtime_dir / "state",
        runtime_export_dir=runtime_dir / "exports",
        runtime_log_dir=runtime_dir / "logs",
        platform_db_config={
            "host": os.getenv("PLATFORM_DB_HOST", "localhost"),
            "user": os.getenv("PLATFORM_DB_USER", "root"),
            "password": os.getenv("PLATFORM_DB_PASSWORD", "123456"),
            "database": os.getenv("PLATFORM_DB_NAME", "huagong_platform"),
            "charset": "utf8mb4",
            "cursorclass": pymysql.cursors.DictCursor,
            "autocommit": False,
        },
    )
