import re
from functools import wraps

import bcrypt
from flask import abort, redirect, request, session, url_for

from .db import execute, query_all, query_one


phone_pattern = re.compile(r"^1\d{10}$")
password_pattern = re.compile(r"^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{6,10}$")
role_name_map = {
    "platform_super_admin": "平台超级管理员",
    "platform_sys_admin": "平台系统管理员",
    "platform_ops_admin": "平台运营管理员",
    "permission_admin": "权限管理员",
    "audit_admin": "审计管理员",
    "external_personal_user": "外部个人用户",
    "enterprise_admin": "企业管理人员",
    "enterprise_member": "企业人员",
    "government_regulator": "政府人员",
    "government_analyst": "政府分析人员",
    "company_executive": "公司高层",
    "project_manager": "项目经理",
    "administrative_staff": "行政人员",
    "financial_staff": "财务人员",
    "inspection_teacher": "检查老师",
    "intern_staff": "实习人员",
}


def sanitize_next_url(raw_value: str | None) -> str:
    if not raw_value:
        return ""
    if not raw_value.startswith("/") or raw_value.startswith("//"):
        return ""
    return raw_value


def verify_platform_password(raw_password: str, password_hash: str | None) -> bool:
    if not raw_password or not password_hash:
        return False

    if password_hash.startswith("{legacy_plain}"):
        return raw_password == password_hash[len("{legacy_plain}") :]

    if password_hash.startswith("$2"):
        try:
            return bcrypt.checkpw(raw_password.encode("utf-8"), password_hash.encode("utf-8"))
        except ValueError:
            return False

    return raw_password == password_hash


def fetch_platform_user_by_mobile(mobile: str):
    return query_one(
        """
        SELECT
          u.id,
          u.user_code,
          u.login_name,
          u.password_hash,
          u.display_name,
          u.real_name,
          u.mobile,
          u.user_type,
          u.account_status,
          rel.org_id,
          o.org_code,
          o.org_name
        FROM sys_users u
        LEFT JOIN sys_user_org_relations rel
          ON rel.user_id = u.id
         AND rel.deleted_flag = 0
         AND rel.relation_status = 'active'
        LEFT JOIN sys_organizations o
          ON o.id = rel.org_id
         AND o.deleted_flag = 0
        WHERE u.mobile = %s
          AND u.deleted_flag = 0
        ORDER BY rel.is_default_login_org DESC, rel.is_primary DESC, rel.id ASC
        LIMIT 1
        """,
        (mobile,),
    )


def fetch_platform_roles(user_id: int, org_id):
    return query_all(
        """
        SELECT r.role_code, r.role_name
        FROM sys_user_roles ur
        JOIN sys_roles r ON r.id = ur.role_id
        WHERE ur.user_id = %s
          AND ur.deleted_flag = 0
          AND ur.assignment_status = 'active'
          AND r.deleted_flag = 0
          AND r.status = 'active'
          AND (ur.org_id <=> %s OR ur.org_id IS NULL)
        ORDER BY r.sort_no ASC, r.id ASC
        """,
        (user_id, org_id),
    )


def update_platform_login_audit(user_id: int):
    execute(
        """
        UPDATE sys_users
        SET failed_login_count = 0,
            last_login_at = CURRENT_TIMESTAMP(3),
            last_login_ip = %s
        WHERE id = %s
        """,
        (request.headers.get("X-Forwarded-For", request.remote_addr), user_id),
    )


def increase_platform_failed_login(user_id: int):
    execute(
        """
        UPDATE sys_users
        SET failed_login_count = failed_login_count + 1
        WHERE id = %s
        """,
        (user_id,),
    )


def build_current_user(user: dict, role_rows: list[dict]) -> dict:
    return {
        "id": user["id"],
        "user_code": user.get("user_code"),
        "display_name": user.get("display_name") or user.get("real_name") or user.get("login_name"),
        "mobile": user.get("mobile"),
        "org_id": user.get("org_id"),
        "org_code": user.get("org_code"),
        "org_name": user.get("org_name"),
        "role_codes": [row["role_code"] for row in role_rows],
        "user_type": user.get("user_type"),
    }


def role_names_from_rows(role_rows: list[dict]) -> list[str]:
    return [role_name_map.get(row["role_code"], row["role_name"]) for row in role_rows]


def mirror_current_user_session(current_user: dict, role_names: list[str] | None = None) -> None:
    role_names = role_names or []
    session["current_user"] = current_user
    session["platform_logged_in"] = True
    session["platform_user_id"] = current_user["id"]
    session["platform_user_code"] = current_user.get("user_code")
    session["platform_mobile"] = current_user.get("mobile")
    session["platform_display_name"] = current_user.get("display_name")
    session["platform_real_name"] = current_user.get("display_name")
    session["platform_user_type"] = current_user.get("user_type")
    session["platform_org_id"] = current_user.get("org_id")
    session["platform_org_code"] = current_user.get("org_code")
    session["platform_org_name"] = current_user.get("org_name")
    session["platform_role_codes"] = current_user.get("role_codes", [])
    session["platform_role_names"] = role_names


def set_current_user_session(user: dict) -> dict:
    role_rows = fetch_platform_roles(user["id"], user.get("org_id"))
    current_user = build_current_user(user, role_rows)
    mirror_current_user_session(current_user, role_names_from_rows(role_rows))
    return current_user


def get_current_user() -> dict | None:
    current_user = session.get("current_user")
    if isinstance(current_user, dict) and current_user.get("id"):
        return current_user

    if not session.get("platform_logged_in"):
        return None

    legacy_user_id = session.get("platform_user_id")
    if not legacy_user_id:
        return None

    current_user = {
        "id": legacy_user_id,
        "user_code": session.get("platform_user_code"),
        "display_name": session.get("platform_display_name"),
        "mobile": session.get("platform_mobile"),
        "org_id": session.get("platform_org_id"),
        "org_code": session.get("platform_org_code"),
        "org_name": session.get("platform_org_name"),
        "role_codes": session.get("platform_role_codes", []),
        "user_type": session.get("platform_user_type"),
    }
    session["current_user"] = current_user
    return current_user


def get_current_role_names() -> list[str]:
    return session.get("platform_role_names", [])


def is_logged_in() -> bool:
    return bool(get_current_user())


def clear_current_user_session() -> None:
    for key in [
        "current_user",
        "platform_logged_in",
        "platform_user_id",
        "platform_user_code",
        "platform_mobile",
        "platform_display_name",
        "platform_real_name",
        "platform_user_type",
        "platform_org_id",
        "platform_org_code",
        "platform_org_name",
        "platform_role_codes",
        "platform_role_names",
        "user_id",
        "username",
        "role",
        "max_reports",
        "risk_report_auth_mode",
        "risk_report_legacy_user_id",
        "risk_report_legacy_username",
    ]:
        session.pop(key, None)


def redirect_to_login(next_url: str | None = None):
    return redirect(url_for("platform.login_view", next=sanitize_next_url(next_url)))


def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not is_logged_in():
            return redirect_to_login(request.path)
        return view_func(*args, **kwargs)

    return wrapper


def role_required(*required_roles: str):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            current_user = get_current_user()
            if not current_user:
                return redirect_to_login(request.path)
            if required_roles and not set(current_user.get("role_codes", [])).intersection(required_roles):
                abort(403)
            return view_func(*args, **kwargs)

        return wrapper

    return decorator


def module_access_required(module_slug: str):
    from .module_registry import get_module, user_can_access

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            current_user = get_current_user()
            if not current_user:
                return redirect_to_login(request.path)

            module = get_module(module_slug)
            if module is None:
                abort(404)
            if not user_can_access(module, current_user.get("role_codes", [])):
                abort(403)
            return view_func(*args, **kwargs)

        return wrapper

    return decorator
