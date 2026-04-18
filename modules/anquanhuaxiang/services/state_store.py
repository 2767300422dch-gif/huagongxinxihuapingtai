import copy
import json
from pathlib import Path

from core.auth import get_current_user
from core.db import execute, query_one
from core.paths import runtime_state_dir


MAX_ISSUES_PER_COMPANY = 1000
INITIAL_ISSUE_ROWS = 10
DEFAULT_COMPANY_COUNT = 10

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LEGACY_STATE_FILE = DATA_DIR / "company_state.json"
LEGACY_USER_STATE_DIR = DATA_DIR / "user_states"
STATE_ROOT_DIR = runtime_state_dir("portrait")
STATE_FILE = STATE_ROOT_DIR / "company_state.json"
USER_STATE_DIR = STATE_ROOT_DIR

_STATE_SCHEMA_READY = False


def _to_text(value) -> str:
    return str(value).strip() if value is not None else ""


def _current_user_id() -> int:
    current_user = get_current_user() or {}
    user_id = current_user.get("id")
    try:
        return int(user_id) if user_id is not None else 0
    except (TypeError, ValueError):
        return 0


def ensure_state_schema() -> None:
    global _STATE_SCHEMA_READY
    if _STATE_SCHEMA_READY:
        return

    execute(
        """
        CREATE TABLE IF NOT EXISTS portrait_workspace_states (
          id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
          sys_user_id BIGINT UNSIGNED NOT NULL,
          state_json LONGTEXT NOT NULL,
          active_company_count INT NOT NULL DEFAULT 0,
          created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
          updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
          UNIQUE KEY uk_portrait_workspace_states_user (sys_user_id),
          KEY idx_portrait_workspace_states_updated (updated_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )
    _STATE_SCHEMA_READY = True


def blank_issue() -> dict:
    return {"desc": "", "ren": "", "ji": "", "huan": "", "guan": ""}


def default_company_names() -> list[str]:
    return [f"企业{i + 1}" for i in range(DEFAULT_COMPANY_COUNT)]


def build_empty_state(company_count: int = DEFAULT_COMPANY_COUNT) -> dict:
    normalized_count = max(DEFAULT_COMPANY_COUNT, int(company_count or 0))
    return {
        "companies": [
            {"name": "", "issues": [blank_issue() for _ in range(INITIAL_ISSUE_ROWS)]}
            for _ in range(normalized_count)
        ]
    }


def _company_has_issue_content(company: dict) -> bool:
    issues = company.get("issues", [])
    if not isinstance(issues, list):
        return False

    for issue in issues:
        if not isinstance(issue, dict):
            continue
        if any(_to_text(issue.get(field)) for field in ("desc", "ren", "ji", "huan", "guan")):
            return True
    return False


def company_has_content(company: dict) -> bool:
    if not isinstance(company, dict):
        return False
    return bool(_to_text(company.get("name"))) or _company_has_issue_content(company)


def normalize_company(company: dict, fallback_name: str = "") -> dict:
    raw_issues = company.get("issues", []) if isinstance(company, dict) else []
    if not isinstance(raw_issues, list):
        raw_issues = []

    issues = []
    limit = min(MAX_ISSUES_PER_COMPANY, len(raw_issues))
    for row_idx in range(limit):
        issue = raw_issues[row_idx]
        if not isinstance(issue, dict):
            continue
        issues.append(
            {
                "desc": _to_text(issue.get("desc")),
                "ren": _to_text(issue.get("ren")),
                "ji": _to_text(issue.get("ji")),
                "huan": _to_text(issue.get("huan")),
                "guan": _to_text(issue.get("guan")),
            }
        )

    if len(issues) < INITIAL_ISSUE_ROWS:
        issues.extend(blank_issue() for _ in range(INITIAL_ISSUE_ROWS - len(issues)))

    return {
        "name": _to_text((company or {}).get("name")) or _to_text(fallback_name),
        "issues": issues,
    }


def count_active_companies(state: dict) -> int:
    companies = state.get("companies", []) if isinstance(state, dict) else []
    return sum(1 for company in companies if company_has_content(company))


def _legacy_state_candidates() -> list[Path]:
    user_id = _current_user_id()
    candidates = []
    if user_id:
        candidates.extend(
            [
                USER_STATE_DIR / f"company_state_user_{user_id}.json",
                LEGACY_USER_STATE_DIR / f"company_state_user_{user_id}.json",
            ]
        )
    candidates.extend([STATE_FILE, LEGACY_STATE_FILE])

    unique_candidates = []
    seen = set()
    for path in candidates:
        key = str(path.resolve()) if path.exists() else str(path)
        if key in seen:
            continue
        seen.add(key)
        unique_candidates.append(path)
    return unique_candidates


def _load_legacy_state() -> dict | None:
    for candidate in _legacy_state_candidates():
        if not candidate.exists() or not candidate.is_file():
            continue
        try:
            with candidate.open("r", encoding="utf-8") as file:
                raw_state = json.load(file)
        except Exception:
            continue
        if isinstance(raw_state, dict):
            return raw_state
    return None


def ensure_state_shape(state: dict, company_names: list[str]) -> dict:
    companies = state.get("companies", []) if isinstance(state, dict) else []
    if not isinstance(companies, list):
        companies = []

    normalized = []
    target_count = max(DEFAULT_COMPANY_COUNT, len(companies), len(company_names))
    for idx in range(target_count):
        default_name = company_names[idx] if idx < len(company_names) else f"企业{idx + 1}"
        if idx < len(companies) and isinstance(companies[idx], dict):
            if company_has_content(companies[idx]):
                normalized.append(normalize_company(companies[idx], default_name))
            else:
                normalized.append({"name": "", "issues": [blank_issue() for _ in range(INITIAL_ISSUE_ROWS)]})
        else:
            normalized.append({"name": "", "issues": [blank_issue() for _ in range(INITIAL_ISSUE_ROWS)]})

    return {"companies": normalized}


def _load_state_from_db() -> dict | None:
    ensure_state_schema()
    row = query_one(
        """
        SELECT state_json
        FROM portrait_workspace_states
        WHERE sys_user_id = %s
        LIMIT 1
        """,
        (_current_user_id(),),
    )
    if not row:
        return None

    raw_json = _to_text(row.get("state_json"))
    if not raw_json:
        return None

    try:
        state = json.loads(raw_json)
    except Exception:
        return None
    return state if isinstance(state, dict) else None


def load_state(company_names: list[str]) -> dict:
    state = _load_state_from_db()
    if state is None:
        state = _load_legacy_state()

    if not isinstance(state, dict):
        state = build_empty_state(max(DEFAULT_COMPANY_COUNT, len(company_names)))

    normalized_state = ensure_state_shape(state, company_names)
    save_state(normalized_state)
    return normalized_state


def save_state(state: dict) -> None:
    ensure_state_schema()
    normalized_state = ensure_state_shape(state, [])
    execute(
        """
        INSERT INTO portrait_workspace_states (
          sys_user_id,
          state_json,
          active_company_count
        ) VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
          state_json = VALUES(state_json),
          active_company_count = VALUES(active_company_count)
        """,
        (
            _current_user_id(),
            json.dumps(normalized_state, ensure_ascii=False),
            count_active_companies(normalized_state),
        ),
    )


def _build_name_lookup(companies: list[dict]) -> set[str]:
    lookup = set()
    for company in companies:
        name = _to_text((company or {}).get("name"))
        if name:
            lookup.add(name.casefold())
    return lookup


def _next_unique_company_name(base_name: str, existing_names: set[str]) -> tuple[str, bool]:
    normalized_name = _to_text(base_name)
    if not normalized_name:
        return normalized_name, False

    if normalized_name.casefold() not in existing_names:
        return normalized_name, False

    suffix = 1
    while True:
        candidate = f"{normalized_name}{suffix}"
        if candidate.casefold() not in existing_names:
            return candidate, True
        suffix += 1


def merge_imported_companies(base_state: dict, imported_companies: list[dict]) -> tuple[dict, dict]:
    merged_state = ensure_state_shape(copy.deepcopy(base_state), [])
    companies = merged_state["companies"]
    active_before = count_active_companies(merged_state)
    existing_names = _build_name_lookup(companies)

    added_count = 0
    renamed_count = 0

    for imported in imported_companies or []:
        normalized_company = normalize_company(imported)
        unique_name, was_renamed = _next_unique_company_name(normalized_company.get("name"), existing_names)
        normalized_company["name"] = unique_name

        target_index = None
        for idx, company in enumerate(companies):
            if not company_has_content(company):
                target_index = idx
                break

        if target_index is None:
            target_index = len(companies)
            companies.append({"name": "", "issues": [blank_issue() for _ in range(INITIAL_ISSUE_ROWS)]})

        companies[target_index] = normalized_company
        if unique_name:
            existing_names.add(unique_name.casefold())
        added_count += 1
        if was_renamed:
            renamed_count += 1

    merged_state = ensure_state_shape(merged_state, [])
    return merged_state, {
        "added_count": added_count,
        "renamed_count": renamed_count,
        "active_before": active_before,
        "active_after": count_active_companies(merged_state),
    }
