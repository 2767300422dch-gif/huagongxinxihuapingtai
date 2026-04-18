from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

from core.db import execute_in_txn, query_all, query_one


def _build_scope_filter(scope: dict, current_user_id: int) -> tuple[str, list]:
    level = scope.get("level")
    if level == "all":
        return "1=1", []
    if level == "self":
        return "(r.uploaded_by_user_id = %s OR r.inspector_user_id = %s)", [current_user_id, current_user_id]
    if level in {"project", "company"}:
        project_org_ids = [int(org_id) for org_id in scope.get("project_org_ids", []) if org_id]
        if not project_org_ids:
            return "1=0", []
        placeholders = ",".join(["%s"] * len(project_org_ids))
        return f"r.project_org_id IN ({placeholders})", project_org_ids
    return "1=0", []


def list_reports_for_scope(scope: dict, current_user_id: int) -> list[dict]:
    filter_sql, params = _build_scope_filter(scope, current_user_id)
    return query_all(
        f"""
        SELECT
          r.id,
          r.report_code,
          r.report_title,
          r.project_org_id,
          r.owner_org_id,
          r.uploaded_by_user_id,
          r.inspector_user_id,
          r.inspect_type,
          r.report_date,
          r.report_status,
          r.summary_text,
          r.created_at,
          r.updated_at,
          project_org.org_name AS project_org_name,
          owner_org.org_name AS owner_org_name,
          uploader.display_name AS uploaded_by_name,
          inspector.display_name AS inspector_name,
          latest_file.file_id AS latest_file_id,
          latest_file.original_name AS latest_file_name
        FROM inspect_reports r
        LEFT JOIN sys_organizations project_org
          ON project_org.id = r.project_org_id
         AND project_org.deleted_flag = 0
        LEFT JOIN sys_organizations owner_org
          ON owner_org.id = r.owner_org_id
         AND owner_org.deleted_flag = 0
        LEFT JOIN sys_users uploader
          ON uploader.id = r.uploaded_by_user_id
         AND uploader.deleted_flag = 0
        LEFT JOIN sys_users inspector
          ON inspector.id = r.inspector_user_id
         AND inspector.deleted_flag = 0
        LEFT JOIN (
          SELECT
            irf.report_id,
            sf.id AS file_id,
            sf.original_name
          FROM inspect_report_files irf
          JOIN sys_files sf
            ON sf.id = irf.file_id
           AND sf.deleted_flag = 0
          JOIN (
            SELECT report_id, MAX(id) AS latest_mapping_id
            FROM inspect_report_files
            WHERE file_role = 'original'
            GROUP BY report_id
          ) latest
            ON latest.latest_mapping_id = irf.id
        ) latest_file
          ON latest_file.report_id = r.id
        WHERE r.deleted_flag = 0
          AND {filter_sql}
        ORDER BY r.report_date DESC, r.updated_at DESC, r.id DESC
        """,
        tuple(params),
    )


def get_report_detail(report_id: int) -> dict | None:
    report = query_one(
        """
        SELECT
          r.id,
          r.report_code,
          r.report_title,
          r.project_org_id,
          r.owner_org_id,
          r.uploaded_by_user_id,
          r.inspector_user_id,
          r.inspect_type,
          r.report_date,
          r.source_type,
          r.report_status,
          r.summary_text,
          r.report_text_snapshot,
          r.created_at,
          r.updated_at,
          project_org.org_name AS project_org_name,
          project_org.org_code AS project_org_code,
          owner_org.org_name AS owner_org_name,
          uploader.display_name AS uploaded_by_name,
          uploader.mobile AS uploaded_by_mobile,
          inspector.display_name AS inspector_name,
          inspector.mobile AS inspector_mobile
        FROM inspect_reports r
        LEFT JOIN sys_organizations project_org
          ON project_org.id = r.project_org_id
         AND project_org.deleted_flag = 0
        LEFT JOIN sys_organizations owner_org
          ON owner_org.id = r.owner_org_id
         AND owner_org.deleted_flag = 0
        LEFT JOIN sys_users uploader
          ON uploader.id = r.uploaded_by_user_id
         AND uploader.deleted_flag = 0
        LEFT JOIN sys_users inspector
          ON inspector.id = r.inspector_user_id
         AND inspector.deleted_flag = 0
        WHERE r.id = %s
          AND r.deleted_flag = 0
        """,
        (report_id,),
    )
    if not report:
        return None
    report["files"] = list_report_files(report_id)
    return report


def list_report_files(report_id: int) -> list[dict]:
    return query_all(
        """
        SELECT
          irf.id,
          irf.file_role,
          sf.id AS file_id,
          sf.original_name,
          sf.storage_path,
          sf.mime_type,
          sf.size_bytes,
          sf.uploaded_at
        FROM inspect_report_files irf
        JOIN sys_files sf
          ON sf.id = irf.file_id
         AND sf.deleted_flag = 0
        WHERE irf.report_id = %s
        ORDER BY
          CASE irf.file_role WHEN 'original' THEN 0 ELSE 1 END,
          irf.created_at DESC,
          irf.id DESC
        """,
        (report_id,),
    )


def get_report_file(report_id: int, file_id: int) -> dict | None:
    return query_one(
        """
        SELECT
          irf.file_role,
          sf.id AS file_id,
          sf.original_name,
          sf.storage_path,
          sf.mime_type,
          sf.size_bytes
        FROM inspect_report_files irf
        JOIN sys_files sf
          ON sf.id = irf.file_id
         AND sf.deleted_flag = 0
        WHERE irf.report_id = %s
          AND irf.file_id = %s
        LIMIT 1
        """,
        (report_id, file_id),
    )


def list_project_departments(project_org_ids: list[int] | None = None) -> list[dict]:
    if project_org_ids == []:
        return []
    if project_org_ids:
        placeholders = ",".join(["%s"] * len(project_org_ids))
        sql = f"""
            SELECT id, org_code, org_name
            FROM sys_organizations
            WHERE deleted_flag = 0
              AND service_status = 'active'
              AND org_type = 'project_department'
              AND id IN ({placeholders})
            ORDER BY org_name ASC
        """
        return query_all(sql, tuple(project_org_ids))
    return query_all(
        """
        SELECT id, org_code, org_name
        FROM sys_organizations
        WHERE deleted_flag = 0
          AND service_status = 'active'
          AND org_type = 'project_department'
        ORDER BY org_name ASC
        """
    )


def get_project_department(project_org_id: int) -> dict | None:
    return query_one(
        """
        SELECT id, org_code, org_name, parent_org_id, root_org_id
        FROM sys_organizations
        WHERE id = %s
          AND deleted_flag = 0
          AND service_status = 'active'
          AND org_type = 'project_department'
        LIMIT 1
        """,
        (project_org_id,),
    )


def list_inspection_teachers(project_org_ids: list[int] | None = None) -> list[dict]:
    params: list[int] = []
    project_filter = ""
    if project_org_ids == []:
        return []
    if project_org_ids:
        placeholders = ",".join(["%s"] * len(project_org_ids))
        project_filter = f" AND rel.org_id IN ({placeholders}) "
        params.extend(project_org_ids)

    return query_all(
        f"""
        SELECT DISTINCT
          u.id,
          u.display_name,
          u.mobile,
          rel.org_id,
          org.org_name AS org_name
        FROM sys_users u
        JOIN sys_user_roles ur
          ON ur.user_id = u.id
         AND ur.deleted_flag = 0
         AND ur.assignment_status = 'active'
        JOIN sys_roles r
          ON r.id = ur.role_id
         AND r.role_code = 'inspection_teacher'
         AND r.deleted_flag = 0
         AND r.status = 'active'
        JOIN sys_user_org_relations rel
          ON rel.user_id = u.id
         AND rel.deleted_flag = 0
         AND rel.relation_status = 'active'
        JOIN sys_organizations org
          ON org.id = rel.org_id
         AND org.deleted_flag = 0
         AND org.service_status = 'active'
         AND org.org_type = 'project_department'
        WHERE u.deleted_flag = 0
          AND u.account_status = 'active'
          {project_filter}
        ORDER BY org.org_name ASC, u.display_name ASC
        """,
        tuple(params),
    )


def _insert_operation_log(cursor, current_user: dict, report_id: int, operation_type: str, operation_name: str, payload: dict) -> None:
    cursor.execute(
        """
        INSERT INTO sys_operation_logs (
          trace_id, operator_user_id, operator_org_id, module_code,
          object_type, object_id, operation_type, operation_name,
          request_method, request_path, request_ip, request_payload,
          response_status, response_message, success_flag
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            f"TRACE_{uuid4().hex[:24].upper()}",
            current_user.get("id"),
            current_user.get("org_id"),
            "inspect_center",
            "inspect_report",
            report_id,
            operation_type,
            operation_name,
            "POST",
            "/inspect",
            None,
            json.dumps(payload, ensure_ascii=False),
            200,
            "ok",
            1,
        ),
    )


def create_report(current_user: dict, payload: dict, file_meta: dict) -> int:
    def txn(conn, cursor):
        report_code = f"INSP_{uuid4().hex[:20].upper()}"
        cursor.execute(
            """
            INSERT INTO inspect_reports (
              report_code, report_title, project_org_id, owner_org_id, uploaded_by_user_id, inspector_user_id,
              inspect_type, report_date, source_type, report_status, summary_text,
              created_by, updated_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'upload', 'uploaded', %s, %s, %s)
            """,
            (
                report_code,
                payload["report_title"],
                payload["project_org_id"],
                payload["owner_org_id"],
                current_user.get("id"),
                payload["inspector_user_id"],
                payload["inspect_type"],
                payload["report_date"],
                payload.get("summary_text") or None,
                current_user.get("id"),
                current_user.get("id"),
            ),
        )
        report_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO sys_files (
              file_code, storage_provider, storage_path, original_name, stored_name,
              extension_name, mime_type, size_bytes, checksum_sha256, access_level,
              owner_user_id, owner_org_id, source_module, source_table_name, source_object_id,
              upload_status, created_by, updated_by
            ) VALUES (%s, 'local', %s, %s, %s, %s, %s, %s, %s, 'private', %s, %s, 'inspect_center', 'inspect_reports', %s, 'uploaded', %s, %s)
            """,
            (
                file_meta["file_code"],
                file_meta["storage_path"],
                file_meta["original_name"],
                file_meta["stored_name"],
                file_meta.get("extension_name") or None,
                file_meta.get("mime_type") or None,
                file_meta["size_bytes"],
                file_meta.get("checksum_sha256"),
                payload["inspector_user_id"],
                payload["owner_org_id"],
                report_id,
                current_user.get("id"),
                current_user.get("id"),
            ),
        )
        file_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO inspect_report_files (report_id, file_id, file_role)
            VALUES (%s, %s, 'original')
            """,
            (report_id, file_id),
        )

        _insert_operation_log(
            cursor,
            current_user,
            report_id,
            "create",
            "创建检查报告",
            {"after": {"report_title": payload["report_title"], "project_org_id": payload["project_org_id"], "file_name": file_meta["original_name"]}},
        )
        return report_id

    return execute_in_txn(txn)


def update_report(current_user: dict, report_id: int, before_snapshot: dict, payload: dict, file_meta: dict | None = None) -> None:
    def txn(conn, cursor):
        cursor.execute(
            """
            UPDATE inspect_reports
            SET report_title = %s,
                project_org_id = %s,
                owner_org_id = %s,
                inspector_user_id = %s,
                inspect_type = %s,
                report_date = %s,
                summary_text = %s,
                updated_by = %s
            WHERE id = %s
              AND deleted_flag = 0
            """,
            (
                payload["report_title"],
                payload["project_org_id"],
                payload["owner_org_id"],
                payload["inspector_user_id"],
                payload["inspect_type"],
                payload["report_date"],
                payload.get("summary_text") or None,
                current_user.get("id"),
                report_id,
            ),
        )

        if file_meta:
            cursor.execute(
                """
                UPDATE inspect_report_files
                SET file_role = 'attachment'
                WHERE report_id = %s
                  AND file_role = 'original'
                """,
                (report_id,),
            )
            cursor.execute(
                """
                INSERT INTO sys_files (
                  file_code, storage_provider, storage_path, original_name, stored_name,
                  extension_name, mime_type, size_bytes, checksum_sha256, access_level,
                  owner_user_id, owner_org_id, source_module, source_table_name, source_object_id,
                  upload_status, created_by, updated_by
                ) VALUES (%s, 'local', %s, %s, %s, %s, %s, %s, %s, 'private', %s, %s, 'inspect_center', 'inspect_reports', %s, 'uploaded', %s, %s)
                """,
                (
                    file_meta["file_code"],
                    file_meta["storage_path"],
                    file_meta["original_name"],
                    file_meta["stored_name"],
                    file_meta.get("extension_name") or None,
                    file_meta.get("mime_type") or None,
                    file_meta["size_bytes"],
                    file_meta.get("checksum_sha256"),
                    payload["inspector_user_id"],
                    payload["owner_org_id"],
                    report_id,
                    current_user.get("id"),
                    current_user.get("id"),
                ),
            )
            file_id = cursor.lastrowid
            cursor.execute(
                """
                INSERT INTO inspect_report_files (report_id, file_id, file_role)
                VALUES (%s, %s, 'original')
                """,
                (report_id, file_id),
            )

        _insert_operation_log(
            cursor,
            current_user,
            report_id,
            "update",
            "修改检查报告",
            {
                "before": {
                    "report_title": before_snapshot["report_title"],
                    "project_org_id": before_snapshot["project_org_id"],
                    "inspector_user_id": before_snapshot["inspector_user_id"],
                    "inspect_type": before_snapshot["inspect_type"],
                    "report_date": str(before_snapshot["report_date"]) if before_snapshot["report_date"] else None,
                },
                "after": {
                    "report_title": payload["report_title"],
                    "project_org_id": payload["project_org_id"],
                    "inspector_user_id": payload["inspector_user_id"],
                    "inspect_type": payload["inspect_type"],
                    "report_date": payload["report_date"],
                    "replaced_file": bool(file_meta),
                },
            },
        )

    execute_in_txn(txn)


def soft_delete_report(current_user: dict, report_id: int, before_snapshot: dict) -> None:
    def txn(conn, cursor):
        cursor.execute(
            """
            UPDATE inspect_reports
            SET deleted_flag = 1,
                deleted_at = CURRENT_TIMESTAMP(3),
                updated_by = %s
            WHERE id = %s
              AND deleted_flag = 0
            """,
            (current_user.get("id"), report_id),
        )
        _insert_operation_log(
            cursor,
            current_user,
            report_id,
            "delete",
            "删除检查报告",
            {
                "before": {
                    "report_title": before_snapshot["report_title"],
                    "project_org_id": before_snapshot["project_org_id"],
                    "inspector_user_id": before_snapshot["inspector_user_id"],
                },
                "after": {"deleted_flag": 1},
            },
        )

    execute_in_txn(txn)


def get_file_path(file_row: dict) -> Path:
    return Path(file_row["storage_path"])
