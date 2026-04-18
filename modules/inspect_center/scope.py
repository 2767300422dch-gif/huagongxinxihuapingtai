from __future__ import annotations

from typing import Callable

from core.db import query_all


ADMIN_ROLE_CODES = {"platform_super_admin", "platform_sys_admin"}
PROJECT_ROLE_CODE = "project_manager"
EXECUTIVE_ROLE_CODE = "company_executive"
TEACHER_ROLE_CODE = "inspection_teacher"


def list_user_org_relations(user_id: int) -> list[dict]:
    return query_all(
        """
        SELECT
          rel.org_id,
          rel.relation_type,
          rel.identity_in_org,
          rel.is_primary,
          rel.is_default_login_org,
          org.org_code,
          org.org_name,
          org.org_type,
          org.parent_org_id
        FROM sys_user_org_relations rel
        JOIN sys_organizations org
          ON org.id = rel.org_id
         AND org.deleted_flag = 0
         AND org.service_status = 'active'
        WHERE rel.user_id = %s
          AND rel.deleted_flag = 0
          AND rel.relation_status = 'active'
        ORDER BY rel.is_default_login_org DESC, rel.is_primary DESC, rel.id ASC
        """,
        (user_id,),
    )


def resolve_descendant_project_org_ids(base_org_ids: list[int]) -> list[int]:
    if not base_org_ids:
        return []

    pending = {int(org_id) for org_id in base_org_ids if org_id}
    visited = set()
    project_org_ids = set()

    while pending:
        placeholders = ",".join(["%s"] * len(pending))
        rows = query_all(
            f"""
            SELECT id, org_type
            FROM sys_organizations
            WHERE deleted_flag = 0
              AND service_status = 'active'
              AND parent_org_id IN ({placeholders})
            """,
            tuple(pending),
        )
        next_pending = set()
        for row in rows:
            child_id = int(row["id"])
            if child_id in visited:
                continue
            visited.add(child_id)
            if row["org_type"] == "project_department":
                project_org_ids.add(child_id)
            next_pending.add(child_id)
        pending = next_pending

    return sorted(project_org_ids)


def build_scope_decision(
    current_user: dict,
    relations: list[dict],
    descendant_resolver: Callable[[list[int]], list[int]] | None = None,
) -> dict:
    descendant_resolver = descendant_resolver or resolve_descendant_project_org_ids
    role_codes = set((current_user or {}).get("role_codes", []))
    user_id = (current_user or {}).get("id")

    if not user_id:
        return {"status": "forbidden", "message": "未识别到当前登录账号。"}

    if role_codes.intersection(ADMIN_ROLE_CODES):
        return {
            "status": "ok",
            "level": "all",
            "project_org_ids": [],
            "upload_project_org_ids": [],
            "default_project_org_id": None,
            "message": "",
        }

    project_relations = [
        row
        for row in relations
        if row.get("org_type") == "project_department" and row.get("org_id")
    ]

    if TEACHER_ROLE_CODE in role_codes:
        teacher_project_ids = sorted({int(row["org_id"]) for row in project_relations})
        if not teacher_project_ids:
            return {
                "status": "invalid",
                "message": "当前检查老师账号未绑定项目部，无法进入检查报告中心，请联系管理员配置项目部归属。",
            }
        return {
            "status": "ok",
            "level": "self",
            "project_org_ids": teacher_project_ids,
            "upload_project_org_ids": teacher_project_ids,
            "default_project_org_id": teacher_project_ids[0],
            "message": "",
        }

    if PROJECT_ROLE_CODE in role_codes:
        managed_project_ids = sorted(
            {
                int(row["org_id"])
                for row in project_relations
                if row.get("relation_type") == "project_manager"
            }
        )
        if not managed_project_ids:
            return {
                "status": "invalid",
                "message": "当前项目经理账号未绑定负责项目部，无法进入检查报告中心，请联系管理员配置项目部权限。",
            }
        return {
            "status": "ok",
            "level": "project",
            "project_org_ids": managed_project_ids,
            "upload_project_org_ids": [],
            "default_project_org_id": managed_project_ids[0],
            "message": "",
        }

    if EXECUTIVE_ROLE_CODE in role_codes:
        base_org_ids = sorted(
            {
                int(row["org_id"])
                for row in relations
                if row.get("org_id") and row.get("org_type") in {"department", "enterprise", "government"}
            }
        )
        if not base_org_ids and current_user.get("org_id"):
            base_org_ids = [int(current_user["org_id"])]
        return {
            "status": "ok",
            "level": "company",
            "project_org_ids": descendant_resolver(base_org_ids),
            "upload_project_org_ids": [],
            "default_project_org_id": None,
            "message": "",
        }

    return {"status": "forbidden", "message": "当前账号未开通检查报告中心访问权限。"}


def build_inspect_scope(current_user: dict) -> dict:
    current_user = current_user or {}
    relations = list_user_org_relations(current_user.get("id"))
    scope = build_scope_decision(current_user, relations)
    scope["relations"] = relations
    return scope


def can_upload(scope: dict) -> bool:
    return scope.get("status") == "ok" and scope.get("level") in {"self", "all"}


def can_view_report(scope: dict, current_user: dict, report: dict) -> bool:
    if scope.get("status") != "ok" or not report:
        return False

    level = scope.get("level")
    current_user_id = (current_user or {}).get("id")
    if level == "all":
        return True
    if level == "self":
        return report.get("uploaded_by_user_id") == current_user_id or report.get("inspector_user_id") == current_user_id
    if level in {"project", "company"}:
        return report.get("project_org_id") in set(scope.get("project_org_ids", []))
    return False


def can_edit_report(scope: dict, current_user: dict, report: dict) -> bool:
    if not can_view_report(scope, current_user, report):
        return False
    level = scope.get("level")
    if level == "company":
        return False
    return True


def can_delete_report(scope: dict, current_user: dict, report: dict) -> bool:
    return can_edit_report(scope, current_user, report)


def can_download_report(scope: dict, current_user: dict, report: dict) -> bool:
    return can_view_report(scope, current_user, report)
