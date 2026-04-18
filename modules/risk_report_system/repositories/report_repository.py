from copy import deepcopy

from core.db import query_all

from ..services.auth_bridge import get_report_ownership_context, query_owned_all, query_owned_one


REPORT_SUMMARY_SQL = """
    SELECT r.id, r.report_name, r.status, r.project_id, p.project_name, p.product_code, p.owner_id
    FROM report r
    JOIN project p ON r.project_id = p.id
    WHERE r.id=%s AND p.owner_id=%s
    LIMIT 1
"""

OWNERSHIP_META = {
    "self": {"code": "self", "label": "本人报告", "badge_class": "ownership-self"},
    "managed": {"code": "managed", "label": "他人报告", "badge_class": "ownership-managed"},
    "historical": {"code": "historical", "label": "历史报告", "badge_class": "ownership-historical"},
    "unknown": {"code": "unknown", "label": "未知归属", "badge_class": "ownership-unknown"},
}


def fetch_report_summary(report_id, owner_id):
    return query_owned_one(REPORT_SUMMARY_SQL, (report_id, owner_id))


def fetch_project_summary(project_id, owner_id):
    return query_owned_one(
        """
        SELECT id, project_name, product_code, owner_id
        FROM project
        WHERE id=%s AND owner_id=%s
        LIMIT 1
        """,
        (project_id, owner_id),
        owner_column="owner_id",
    )


def list_product_reports(owner_id, product_code):
    reports = query_owned_all(
        """
        SELECT r.id, r.report_name, r.status, r.created_at, p.company_name, p.owner_id
        FROM report r
        JOIN project p ON r.project_id = p.id
        WHERE p.owner_id=%s AND p.product_code=%s
        ORDER BY r.created_at DESC
        """,
        (owner_id, product_code),
    )
    return annotate_report_ownership(reports)


def list_project_reports(project):
    reports = query_all(
        """
        SELECT id, report_name, status, created_at
        FROM report
        WHERE project_id=%s
        ORDER BY created_at DESC
        """,
        (project["id"],),
    )
    return annotate_report_ownership(reports, owner_id=project.get("owner_id"))


def fetch_report_content(report_id, field_keys):
    rows = query_all(
        """
        SELECT field_key, field_value, updated_at
        FROM report_content
        WHERE report_id=%s
        """,
        (report_id,),
    )
    return {
        row["field_key"]: (row["field_value"] if row["field_value"] is not None else "")
        for row in rows
        if row["field_key"] in field_keys
    }


def fetch_report_personnel(report_id):
    return query_all(
        """
        SELECT role, name, department, duty, sort_order
        FROM report_personnel
        WHERE report_id=%s
        ORDER BY
            CASE role WHEN 'leader' THEN 1 WHEN 'deputy' THEN 2 ELSE 3 END,
            sort_order ASC, id ASC
        """,
        (report_id,),
    )


def classify_report_ownership(owner_id, context=None):
    ownership = OWNERSHIP_META["unknown"]
    if owner_id is None:
        result = deepcopy(ownership)
        result["owner_display_name"] = ""
        return result

    context = context or get_report_ownership_context()
    current_owner_id = context.get("current_owner_id")
    historical_owner_ids = context.get("historical_owner_ids", set())
    managed_owner_ids = context.get("managed_owner_ids", set())
    owner_display_names = context.get("owner_display_names", {})

    if current_owner_id is not None and int(owner_id) == int(current_owner_id):
        ownership = OWNERSHIP_META["self"]
    elif int(owner_id) in historical_owner_ids:
        ownership = OWNERSHIP_META["historical"]
    elif int(owner_id) in managed_owner_ids:
        ownership = OWNERSHIP_META["managed"]

    result = deepcopy(ownership)
    result["owner_display_name"] = owner_display_names.get(int(owner_id), "")
    return result


def annotate_report_ownership(reports, owner_id=None):
    context = get_report_ownership_context()
    annotated = []
    for report in reports or []:
        item = dict(report)
        item_owner_id = item.get("owner_id", owner_id)
        item.update(classify_report_ownership(item_owner_id, context))
        annotated.append(item)
    return annotated
