from __future__ import annotations

import re
from datetime import date

from flask import Blueprint, abort, redirect, render_template, request, send_file, url_for

from core.auth import get_current_user, login_required, module_access_required

from .repository import (
    create_report,
    get_file_path,
    get_project_department,
    get_report_detail,
    get_report_file,
    list_inspection_teachers,
    list_project_departments,
    list_reports_for_scope,
    soft_delete_report,
    update_report,
)
from .scope import (
    build_inspect_scope,
    can_delete_report,
    can_download_report,
    can_edit_report,
    can_upload,
    can_view_report,
)
from .storage import persist_report_file, remove_stored_file


inspect_center_bp = Blueprint("inspect_center", __name__, template_folder="templates")


def _parse_report_date(raw_value: str) -> str | None:
    text = (raw_value or "").strip()
    if not text:
        return None

    compact_match = re.fullmatch(r"(\d{4})(\d{2})(\d{2})", text)
    if compact_match:
        try:
            return date(
                int(compact_match.group(1)),
                int(compact_match.group(2)),
                int(compact_match.group(3)),
            ).isoformat()
        except ValueError:
            return None

    normalized_match = re.fullmatch(r"(\d{4})\D+(\d{1,2})\D+(\d{1,2})\D*", text)
    if not normalized_match:
        return None
    try:
        return date(
            int(normalized_match.group(1)),
            int(normalized_match.group(2)),
            int(normalized_match.group(3)),
        ).isoformat()
    except ValueError:
        return None


def _scope_context(current_user: dict) -> tuple[dict, list[dict], list[dict], str | None]:
    scope = build_inspect_scope(current_user)
    if scope.get("status") != "ok":
        return scope, [], [], scope.get("message")

    if scope.get("level") == "all":
        project_options = list_project_departments()
        teacher_options = list_inspection_teachers()
    else:
        project_options = list_project_departments(scope.get("upload_project_org_ids") or scope.get("project_org_ids"))
        teacher_options = list_inspection_teachers(scope.get("project_org_ids"))
    return scope, project_options, teacher_options, None


def _render_list(current_user: dict, scope: dict, config_error: str | None = None, message: str = "", error: str = "", status_code: int = 200):
    reports = []
    if scope.get("status") == "ok":
        reports = list_reports_for_scope(scope, current_user["id"])
    return (
        render_template(
            "inspect_center/index.html",
            reports=reports,
            scope=scope,
            config_error=config_error,
            message=message,
            error=error,
            can_upload_reports=can_upload(scope),
            can_manage_all=scope.get("level") == "all",
        ),
        status_code,
    )


def _resolve_auto_project_name(scope: dict, project_options: list[dict], teacher_options: list[dict], report: dict | None = None) -> str:
    if report and report.get("project_org_name"):
        return report["project_org_name"]

    if scope.get("level") == "all":
        inspector_raw = (request.form.get("inspector_user_id") or "").strip()
        if not inspector_raw and report and report.get("inspector_user_id"):
            inspector_raw = str(report["inspector_user_id"])
        if not inspector_raw:
            return "选择检查老师后自动带出"
        if not inspector_raw.isdigit():
            return "请先选择有效的检查老师"
        org_names = {
            row["org_name"]
            for row in teacher_options
            if row["id"] == int(inspector_raw) and row.get("org_name")
        }
        if len(org_names) == 1:
            return next(iter(org_names))
        if len(org_names) > 1:
            return "该老师绑定了多个项目部"
        return "未匹配到老师所属项目部"

    project_org_id = scope.get("default_project_org_id")
    if not project_org_id and report:
        project_org_id = report.get("project_org_id")
    for org in project_options:
        if org["id"] == project_org_id:
            return org["org_name"]
    if project_org_id:
        project_org = get_project_department(project_org_id)
        if project_org:
            return project_org["org_name"]
    return "将按数据库中的人员归属自动匹配"


def _validate_form(current_user: dict, scope: dict, teacher_options: list[dict], report: dict | None = None) -> tuple[dict | None, str | None]:
    report_title = (request.form.get("report_title") or "").strip()
    inspect_type = (request.form.get("inspect_type") or "").strip()
    report_date = _parse_report_date(request.form.get("report_date"))
    summary_text = (request.form.get("summary_text") or "").strip()

    if not report_title:
        return None, "请填写报告标题。"
    if not inspect_type:
        return None, "请填写检查类型。"
    if not report_date:
        return None, "请填写正确的报告日期。"

    project_org_id = None
    inspector_user_id = report.get("inspector_user_id") if report else current_user["id"]
    if scope.get("level") == "all":
        inspector_raw = (request.form.get("inspector_user_id") or "").strip()
        if not inspector_raw and report and report.get("inspector_user_id"):
            inspector_raw = str(report["inspector_user_id"])
        if not inspector_raw.isdigit():
            return None, "请选择有效的检查老师。"
        inspector_user_id = int(inspector_raw)
        matching_teachers = [row for row in teacher_options if row["id"] == inspector_user_id and row.get("org_id")]
        if not matching_teachers:
            return None, "所选检查老师不在当前可用范围内。"
        candidate_project_ids = sorted({int(row["org_id"]) for row in matching_teachers})
        if report and report.get("project_org_id") in candidate_project_ids:
            project_org_id = int(report["project_org_id"])
        elif len(candidate_project_ids) == 1:
            project_org_id = candidate_project_ids[0]
        else:
            return None, "所选检查老师绑定了多个项目部，请先在数据库中明确唯一归属。"
    elif report:
        if report.get("project_org_id"):
            project_org_id = int(report["project_org_id"])
    else:
        candidate_project_ids = sorted(
            {
                int(org_id)
                for org_id in (scope.get("upload_project_org_ids") or scope.get("project_org_ids") or [])
                if org_id
            }
        )
        if len(candidate_project_ids) != 1:
            return None, "当前账号未绑定唯一项目部，请先在数据库中配置所属项目部。"
        project_org_id = candidate_project_ids[0]

    if not project_org_id:
        return None, "系统未匹配到所属项目部，请先在数据库中配置人员归属。"

    if report and scope.get("level") in {"project", "company"}:
        allowed_project_ids = set(scope.get("project_org_ids") or [])
        if project_org_id not in allowed_project_ids:
            return None, "当前账号不能修改该项目部的报告。"

    project_org = get_project_department(project_org_id)
    if not project_org:
        return None, "系统未匹配到有效的所属项目部，请先检查数据库配置。"

    return {
        "report_title": report_title,
        "inspect_type": inspect_type,
        "report_date": report_date,
        "summary_text": summary_text,
        "project_org_id": project_org_id,
        "owner_org_id": project_org.get("parent_org_id") or project_org_id,
        "inspector_user_id": inspector_user_id,
    }, None


@inspect_center_bp.route("/")
@login_required
@module_access_required("inspect")
def index():
    current_user = get_current_user() or {}
    scope, _, _, config_error = _scope_context(current_user)
    if config_error:
        return _render_list(current_user, scope, config_error=config_error, status_code=400)
    return _render_list(
        current_user,
        scope,
        message=(request.args.get("msg") or "").strip(),
        error=(request.args.get("error") or "").strip(),
    )


@inspect_center_bp.route("/reports/new", methods=["GET", "POST"])
@login_required
@module_access_required("inspect")
def create():
    current_user = get_current_user() or {}
    scope, project_options, teacher_options, config_error = _scope_context(current_user)
    if config_error:
        return _render_list(current_user, scope, config_error=config_error, status_code=400)
    if not can_upload(scope):
        abort(403)

    form_error = ""
    if request.method == "POST":
        payload, form_error = _validate_form(current_user, scope, teacher_options)
        upload = request.files.get("report_file")
        if not form_error and (not upload or not (upload.filename or "").strip()):
            form_error = "请上传检查报告原始文件。"

        if not form_error and payload and upload:
            file_meta = persist_report_file(upload)
            try:
                report_id = create_report(current_user, payload, file_meta)
            except Exception:
                remove_stored_file(file_meta.get("storage_path"))
                raise
            return redirect(url_for("inspect_center.detail", report_id=report_id, msg="检查报告已上传。"))

    return render_template(
        "inspect_center/form.html",
        page_title="上传检查报告",
        current_user=current_user,
        scope=scope,
        project_options=project_options,
        teacher_options=teacher_options,
        auto_project_name=_resolve_auto_project_name(scope, project_options, teacher_options),
        report=None,
        form_error=form_error,
        message="",
        submit_label="上传报告",
    )


@inspect_center_bp.route("/reports/<int:report_id>")
@login_required
@module_access_required("inspect")
def detail(report_id: int):
    current_user = get_current_user() or {}
    scope, _, _, config_error = _scope_context(current_user)
    if config_error:
        return _render_list(current_user, scope, config_error=config_error, status_code=400)

    report = get_report_detail(report_id)
    if not report:
        abort(404)
    if not can_view_report(scope, current_user, report):
        abort(403)

    return render_template(
        "inspect_center/detail.html",
        report=report,
        current_user=current_user,
        scope=scope,
        can_edit_current=can_edit_report(scope, current_user, report),
        can_delete_current=can_delete_report(scope, current_user, report),
        can_download_current=can_download_report(scope, current_user, report),
        message=(request.args.get("msg") or "").strip(),
    )


@inspect_center_bp.route("/reports/<int:report_id>/edit", methods=["GET", "POST"])
@login_required
@module_access_required("inspect")
def edit(report_id: int):
    current_user = get_current_user() or {}
    scope, project_options, teacher_options, config_error = _scope_context(current_user)
    if config_error:
        return _render_list(current_user, scope, config_error=config_error, status_code=400)

    report = get_report_detail(report_id)
    if not report:
        abort(404)
    if not can_edit_report(scope, current_user, report):
        abort(403)

    form_error = ""
    if request.method == "POST":
        payload, form_error = _validate_form(current_user, scope, teacher_options, report=report)
        file_meta = None
        upload = request.files.get("report_file")
        if not form_error and upload and (upload.filename or "").strip():
            file_meta = persist_report_file(upload)

        if not form_error and payload:
            try:
                update_report(current_user, report_id, report, payload, file_meta=file_meta)
            except Exception:
                if file_meta:
                    remove_stored_file(file_meta.get("storage_path"))
                raise
            return redirect(url_for("inspect_center.detail", report_id=report_id, msg="检查报告已更新。"))

    return render_template(
        "inspect_center/form.html",
        page_title="修改检查报告",
        current_user=current_user,
        scope=scope,
        project_options=project_options,
        teacher_options=teacher_options,
        auto_project_name=_resolve_auto_project_name(scope, project_options, teacher_options, report=report),
        report=report,
        form_error=form_error,
        message="",
        submit_label="保存修改",
    )


@inspect_center_bp.route("/reports/<int:report_id>/download/<int:file_id>")
@login_required
@module_access_required("inspect")
def download(report_id: int, file_id: int):
    current_user = get_current_user() or {}
    scope, _, _, config_error = _scope_context(current_user)
    if config_error:
        return _render_list(current_user, scope, config_error=config_error, status_code=400)

    report = get_report_detail(report_id)
    if not report:
        abort(404)
    if not can_download_report(scope, current_user, report):
        abort(403)

    file_row = get_report_file(report_id, file_id)
    if not file_row:
        abort(404)
    file_path = get_file_path(file_row)
    if not file_path.exists():
        abort(404)

    return send_file(
        file_path,
        as_attachment=True,
        download_name=file_row["original_name"],
        mimetype=file_row.get("mime_type") or "application/octet-stream",
    )


@inspect_center_bp.route("/reports/<int:report_id>/delete", methods=["POST"])
@login_required
@module_access_required("inspect")
def delete(report_id: int):
    current_user = get_current_user() or {}
    scope, _, _, config_error = _scope_context(current_user)
    if config_error:
        return _render_list(current_user, scope, config_error=config_error, status_code=400)

    report = get_report_detail(report_id)
    if not report:
        abort(404)
    if not can_delete_report(scope, current_user, report):
        abort(403)

    soft_delete_report(current_user, report_id, report)
    return redirect(url_for("inspect_center.index", msg="检查报告已删除。"))
