import os

from flask import session

from core.auth import get_current_user
from core.db import execute, get_conn, query_all, query_one


RISK_REPORT_SERVICE_USERNAME = os.getenv("RISK_REPORT_SERVICE_USERNAME", "鍗庡伐骞冲彴")
RISK_REPORT_SERVICE_PASSWORD = os.getenv("RISK_REPORT_SERVICE_PASSWORD", "__platform_internal__")
RISK_REPORT_SERVICE_DISPLAY = os.getenv("RISK_REPORT_SERVICE_DISPLAY", "骞冲彴鐢ㄦ埛")
RISK_REPORT_SERVICE_QUOTA = int(os.getenv("RISK_REPORT_SERVICE_QUOTA", "999999"))
LEGACY_MAPPING_SYSTEM_CODE = "risk_report_runtime"
LEGACY_ADMIN_ROLE_CODES = {"platform_super_admin", "platform_sys_admin"}
HISTORICAL_REPORT_ROLE_CODES = {"platform_super_admin", "platform_sys_admin"}


def get_user_quota(user_id):
    row = query_one("SELECT role, max_reports FROM users WHERE id=%s", (user_id,))
    if not row:
        return None, None
    role = row["role"]
    max_reports = row["max_reports"] if row["max_reports"] is not None else 0
    return role, max_reports


def ensure_legacy_mapping_table():
    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS sys_user_legacy_mappings (
                  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                  sys_user_id BIGINT UNSIGNED NOT NULL,
                  legacy_system_code VARCHAR(64) NOT NULL,
                  legacy_user_id INT NOT NULL,
                  legacy_username VARCHAR(64) NOT NULL,
                  legacy_role VARCHAR(32) NOT NULL,
                  status ENUM('active','inactive') NOT NULL DEFAULT 'active',
                  remark VARCHAR(500) NULL,
                  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
                  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
                  deleted_flag TINYINT(1) NOT NULL DEFAULT 0,
                  deleted_at DATETIME(3) NULL,
                  PRIMARY KEY (id),
                  UNIQUE KEY uk_sys_user_legacy_mappings_sys (sys_user_id, legacy_system_code, deleted_flag),
                  UNIQUE KEY uk_sys_user_legacy_mappings_legacy (legacy_system_code, legacy_user_id, deleted_flag),
                  KEY idx_sys_user_legacy_mappings_username (legacy_system_code, legacy_username)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
        conn.commit()
    finally:
        conn.close()


def _safe_text(value):
    return str(value).strip() if value is not None else ""


def get_platform_binding():
    current_user = get_current_user()
    if not current_user:
        return None

    platform_user_id = current_user["id"]
    platform_user_code = _safe_text(current_user.get("user_code")) or f"SYSU_{platform_user_id}"
    platform_mobile = _safe_text(current_user.get("mobile"))
    platform_name = _safe_text(current_user.get("display_name")) or platform_user_code
    role_codes = set(current_user.get("role_codes", []))
    legacy_role = "admin" if role_codes.intersection(LEGACY_ADMIN_ROLE_CODES) else "customer"
    legacy_quota = RISK_REPORT_SERVICE_QUOTA
    legacy_username = platform_mobile or platform_user_code
    legacy_password = f"__platform_bound__::{platform_user_code}"
    return {
        "platform_user_id": platform_user_id,
        "platform_user_code": platform_user_code,
        "platform_mobile": platform_mobile,
        "platform_name": platform_name,
        "legacy_role": legacy_role,
        "legacy_quota": legacy_quota,
        "legacy_username": legacy_username[:50],
        "legacy_password": legacy_password[:255],
    }


def ensure_service_user():
    user = query_one(
        """
        SELECT id, username, role, max_reports
        FROM users
        WHERE username=%s
        LIMIT 1
        """,
        (RISK_REPORT_SERVICE_USERNAME,),
    )
    if user:
        needs_update = (
            user["role"] != "admin"
            or (user.get("max_reports") or 0) != RISK_REPORT_SERVICE_QUOTA
        )
        if needs_update:
            execute(
                """
                UPDATE users
                SET password=%s, role='admin', max_reports=%s
                WHERE id=%s
                """,
                (RISK_REPORT_SERVICE_PASSWORD, RISK_REPORT_SERVICE_QUOTA, user["id"]),
            )
            user["role"] = "admin"
            user["max_reports"] = RISK_REPORT_SERVICE_QUOTA
        return user

    _, user_id = execute(
        """
        INSERT INTO users (username, password, role, max_reports)
        VALUES (%s, %s, 'admin', %s)
        """,
        (RISK_REPORT_SERVICE_USERNAME, RISK_REPORT_SERVICE_PASSWORD, RISK_REPORT_SERVICE_QUOTA),
    )
    return {
        "id": user_id,
        "username": RISK_REPORT_SERVICE_USERNAME,
        "role": "admin",
        "max_reports": RISK_REPORT_SERVICE_QUOTA,
    }


def can_access_historical_reports():
    current_user = get_current_user() or {}
    return bool(set(current_user.get("role_codes", [])).intersection(HISTORICAL_REPORT_ROLE_CODES))


def ensure_platform_bound_user():
    binding = get_platform_binding()
    if not binding:
        return ensure_service_user()

    ensure_legacy_mapping_table()
    mapping = query_one(
        """
        SELECT legacy_user_id, legacy_username, legacy_role
        FROM sys_user_legacy_mappings
        WHERE sys_user_id=%s
          AND legacy_system_code=%s
          AND deleted_flag=0
        LIMIT 1
        """,
        (binding["platform_user_id"], LEGACY_MAPPING_SYSTEM_CODE),
    )

    if mapping and not can_access_historical_reports():
        if mapping.get("legacy_username") != binding["legacy_username"] or mapping.get("legacy_role") != binding["legacy_role"]:
            mapping = None

    legacy_user = None
    if mapping:
        legacy_user = query_one(
            "SELECT id, username, role, max_reports FROM users WHERE id=%s LIMIT 1",
            (mapping["legacy_user_id"],),
        )

    if not legacy_user:
        legacy_user = query_one(
            "SELECT id, username, role, max_reports FROM users WHERE username=%s LIMIT 1",
            (binding["legacy_username"],),
        )

    if legacy_user:
        needs_update = (
            legacy_user["username"] != binding["legacy_username"]
            or legacy_user["role"] != binding["legacy_role"]
            or (legacy_user.get("max_reports") or 0) != binding["legacy_quota"]
        )
        if needs_update:
            execute(
                """
                UPDATE users
                SET username=%s, password=%s, role=%s, max_reports=%s
                WHERE id=%s
                """,
                (
                    binding["legacy_username"],
                    binding["legacy_password"],
                    binding["legacy_role"],
                    binding["legacy_quota"],
                    legacy_user["id"],
                ),
            )
        legacy_user_id = legacy_user["id"]
    else:
        _, legacy_user_id = execute(
            """
            INSERT INTO users (username, password, role, max_reports)
            VALUES (%s, %s, %s, %s)
            """,
            (
                binding["legacy_username"],
                binding["legacy_password"],
                binding["legacy_role"],
                binding["legacy_quota"],
            ),
        )

    execute(
        """
        INSERT INTO sys_user_legacy_mappings (
          sys_user_id, legacy_system_code, legacy_user_id, legacy_username, legacy_role, status, remark
        ) VALUES (%s, %s, %s, %s, %s, 'active', %s)
        ON DUPLICATE KEY UPDATE
          legacy_user_id = VALUES(legacy_user_id),
          legacy_username = VALUES(legacy_username),
          legacy_role = VALUES(legacy_role),
          status = 'active',
          remark = VALUES(remark),
          updated_at = CURRENT_TIMESTAMP(3)
        """,
        (
            binding["platform_user_id"],
            LEGACY_MAPPING_SYSTEM_CODE,
            legacy_user_id,
            binding["legacy_username"],
            binding["legacy_role"],
            f"缁戝畾骞冲彴璐﹀彿 {binding['platform_name']} ({binding['platform_user_code']})",
        ),
    )

    return query_one(
        "SELECT id, username, role, max_reports FROM users WHERE id=%s LIMIT 1",
        (legacy_user_id,),
    )


def get_managed_owner_ids():
    if not can_access_historical_reports():
        return tuple()

    rows = query_all(
        """
        SELECT DISTINCT id AS owner_id
        FROM users
        WHERE role <> 'admin'
        """
    )
    return tuple(sorted({int(row["owner_id"]) for row in rows if row.get("owner_id")}))


def get_historical_owner_ids():
    if not can_access_historical_reports():
        return tuple()

    rows = query_all(
        """
        SELECT DISTINCT m.legacy_user_id AS owner_id
        FROM sys_user_legacy_mappings m
        JOIN sys_users u ON u.id = m.sys_user_id
        WHERE m.deleted_flag = 0
          AND m.legacy_system_code = %s
          AND COALESCE(m.legacy_username, '') NOT IN (
            COALESCE(u.mobile, ''),
            COALESCE(u.user_code, '')
          )
        UNION
        SELECT DISTINCT p.owner_id AS owner_id
        FROM project p
        LEFT JOIN sys_user_legacy_mappings m
          ON m.legacy_user_id = p.owner_id
         AND m.deleted_flag = 0
         AND m.legacy_system_code = %s
        WHERE m.id IS NULL
        """,
        (LEGACY_MAPPING_SYSTEM_CODE, LEGACY_MAPPING_SYSTEM_CODE),
    )
    return tuple(sorted({int(row["owner_id"]) for row in rows if row.get("owner_id")}))


def get_accessible_owner_ids():
    owner_id = session.get("user_id")
    if not owner_id:
        return tuple()
    owner_ids = [int(owner_id)]
    for managed_owner_id in get_managed_owner_ids():
        if managed_owner_id not in owner_ids:
            owner_ids.append(managed_owner_id)
    for historical_owner_id in get_historical_owner_ids():
        if historical_owner_id not in owner_ids:
            owner_ids.append(historical_owner_id)
    return tuple(owner_ids)


def get_owner_display_names(owner_ids):
    normalized_owner_ids = tuple(sorted({int(owner_id) for owner_id in owner_ids if owner_id}))
    if not normalized_owner_ids:
        return {}

    placeholders = ", ".join(["%s"] * len(normalized_owner_ids))
    rows = query_all(
        f"""
        SELECT
          legacy.id AS owner_id,
          COALESCE(
            NULLIF(u.display_name, ''),
            NULLIF(u.real_name, ''),
            NULLIF(u.login_name, ''),
            NULLIF(legacy.username, '')
          ) AS owner_display_name
        FROM users legacy
        LEFT JOIN sys_user_legacy_mappings m
          ON m.legacy_user_id = legacy.id
         AND m.deleted_flag = 0
         AND m.legacy_system_code = %s
        LEFT JOIN sys_users u
          ON u.id = m.sys_user_id
         AND u.deleted_flag = 0
        WHERE legacy.id IN ({placeholders})
        """,
        (LEGACY_MAPPING_SYSTEM_CODE, *normalized_owner_ids),
    )
    return {
        int(row["owner_id"]): _safe_text(row.get("owner_display_name"))
        for row in rows
        if row.get("owner_id") and _safe_text(row.get("owner_display_name"))
    }


def get_report_ownership_context():
    owner_id = session.get("user_id")
    current_user = get_current_user() or {}
    managed_owner_ids = set(get_managed_owner_ids())
    historical_owner_ids = set(get_historical_owner_ids())
    owner_display_names = get_owner_display_names(managed_owner_ids)
    if owner_id and current_user.get("display_name"):
        owner_display_names[int(owner_id)] = _safe_text(current_user.get("display_name"))
    return {
        "current_owner_id": int(owner_id) if owner_id else None,
        "managed_owner_ids": managed_owner_ids,
        "historical_owner_ids": historical_owner_ids,
        "owner_display_names": owner_display_names,
    }


def bind_owner_filter(sql, params, owner_column="p.owner_id"):
    marker = f"{owner_column}=%s"
    if marker not in sql:
        return sql, params

    owner_ids = get_accessible_owner_ids()
    if not owner_ids:
        return sql, params

    before, after = sql.split(marker, 1)
    owner_param_index = before.count("%s")
    placeholders = ", ".join(["%s"] * len(owner_ids))
    rebound_sql = before + f"{owner_column} IN ({placeholders})" + after
    rebound_params = (
        tuple(params[:owner_param_index])
        + owner_ids
        + tuple(params[owner_param_index + 1 :])
    )
    return rebound_sql, rebound_params


def query_owned_one(sql, params, owner_column="p.owner_id"):
    return query_one(*bind_owner_filter(sql, params, owner_column))


def query_owned_all(sql, params, owner_column="p.owner_id"):
    return query_all(*bind_owner_filter(sql, params, owner_column))


def bootstrap_platform_session():
    user = ensure_platform_bound_user()
    current_user = get_current_user() or {}
    display_name = _safe_text(current_user.get("display_name")) or RISK_REPORT_SERVICE_DISPLAY
    session["user_id"] = user["id"]
    session["username"] = display_name
    session["role"] = user["role"]
    session["max_reports"] = user.get("max_reports") or RISK_REPORT_SERVICE_QUOTA
    session["risk_report_auth_mode"] = "platform_direct"
    session["risk_report_legacy_user_id"] = user["id"]
    session["risk_report_legacy_username"] = user["username"]
    return user
