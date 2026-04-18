import copy
import traceback

from flask import Blueprint, Flask, Response, abort, redirect, render_template, request, send_file, url_for

from core.auth import get_current_user

from .services import (
    DEFAULT_COMPANY_COUNT,
    INITIAL_ISSUE_ROWS,
    MAX_ISSUES_PER_COMPANY,
    blank_issue,
    build_company_heatmap_rows,
    build_empty_state,
    build_import_match_cache,
    build_issue_heatmap_rows,
    calc_company_metrics,
    count_active_companies,
    create_import_history,
    delete_import_history,
    find_company_source_workbook,
    find_import_template_workbook,
    find_score_workbook,
    get_import_history,
    list_import_histories,
    load_default_company_names,
    load_state,
    merge_imported_companies,
    parse_company_import_workbook,
    parse_score_workbook,
    save_state,
    topsis_rank,
)


portrait_bp = Blueprint("portrait", __name__, template_folder="templates")

FACTOR_FIELDS = [
    ("人", "ren"),
    ("机", "ji"),
    ("环", "huan"),
    ("管", "guan"),
]
FACTOR_CODE_TO_LABEL = {code: label for label, code in FACTOR_FIELDS}
QUAL_WEIGHTS = {
    "ren": 0.12,
    "ji": 0.36,
    "huan": 0.05,
    "guan": 0.47,
}

INIT_ERROR = ""
INIT_INFO = {
    "score_workbook": "",
    "company_workbook": "",
}
SCORE_OPTIONS_BY_CODE = {code: [] for _, code in FACTOR_FIELDS}
SCORE_OPTION_LOOKUP = {}
IMPORT_MATCH_CACHE = {}
DEFAULT_COMPANY_NAMES = [f"企业{i + 1}" for i in range(DEFAULT_COMPANY_COUNT)]


def _to_text(value) -> str:
    return str(value).strip() if value is not None else ""


def _to_float(value) -> float:
    if value is None:
        return 0.0
    try:
        return float(value)
    except Exception:
        text = _to_text(value).replace(",", "")
        try:
            return float(text)
        except Exception:
            return 0.0


def _split_option_ids(raw_value: str) -> list[str]:
    raw = _to_text(raw_value)
    if not raw:
        return []
    parts = [_to_text(item) for item in raw.split("||")]
    out = []
    seen = set()
    for part in parts:
        if part and part not in seen:
            out.append(part)
            seen.add(part)
    return out


def _join_option_ids(option_ids: list[str]) -> str:
    clean = []
    seen = set()
    for option_id in option_ids:
        text = _to_text(option_id)
        if text and text not in seen:
            clean.append(text)
            seen.add(text)
    return "||".join(clean)


def render_init_error():
    return render_template("error.html", init_error=INIT_ERROR, init_info=INIT_INFO), 500


def init_runtime():
    global INIT_ERROR
    global INIT_INFO
    global SCORE_OPTIONS_BY_CODE
    global SCORE_OPTION_LOOKUP
    global IMPORT_MATCH_CACHE
    global DEFAULT_COMPANY_NAMES

    try:
        score_workbook = find_score_workbook(FACTOR_FIELDS)
        company_workbook = find_company_source_workbook()
        INIT_INFO["score_workbook"] = str(score_workbook)
        INIT_INFO["company_workbook"] = str(company_workbook) if company_workbook else ""

        SCORE_OPTIONS_BY_CODE, SCORE_OPTION_LOOKUP = parse_score_workbook(score_workbook, FACTOR_FIELDS)
        IMPORT_MATCH_CACHE = build_import_match_cache(SCORE_OPTIONS_BY_CODE)
        DEFAULT_COMPANY_NAMES = load_default_company_names(company_workbook)
        INIT_ERROR = ""
    except Exception:
        INIT_ERROR = traceback.format_exc()
        INIT_INFO["score_workbook"] = ""
        INIT_INFO["company_workbook"] = ""
        SCORE_OPTIONS_BY_CODE = {code: [] for _, code in FACTOR_FIELDS}
        SCORE_OPTION_LOOKUP = {}
        IMPORT_MATCH_CACHE = {}
        DEFAULT_COMPANY_NAMES = [f"企业{i + 1}" for i in range(DEFAULT_COMPANY_COUNT)]


def _history_company_rows(snapshot: dict) -> list[dict]:
    companies = snapshot.get("companies", []) if isinstance(snapshot, dict) else []
    rows = []
    for idx, company in enumerate(companies):
        if not isinstance(company, dict):
            continue
        metrics = calc_company_metrics(company, SCORE_OPTION_LOOKUP, FACTOR_FIELDS)
        company_name = _to_text(company.get("name")) or f"企业{idx + 1}"
        issues = company.get("issues", []) if isinstance(company.get("issues"), list) else []
        issue_preview = []
        for issue in issues:
            if not isinstance(issue, dict):
                continue
            desc = _to_text(issue.get("desc"))
            if desc:
                issue_preview.append(desc)
            if len(issue_preview) >= 3:
                break
        if metrics["hazard_count"] == 0 and not issue_preview and not _to_text(company.get("name")):
            continue
        rows.append(
            {
                "index": idx,
                "name": company_name,
                "hazard_count": metrics["hazard_count"],
                "danger_degree": metrics["danger_degree"],
                "risk_count": metrics["risk_count"],
                "issue_preview": issue_preview,
            }
        )
    return rows


init_runtime()


@portrait_bp.route("/", methods=["GET", "POST"])
def index():
    if INIT_ERROR:
        return render_init_error()

    state = load_state(DEFAULT_COMPANY_NAMES)
    companies = state["companies"]
    msg = _to_text(request.args.get("msg", ""))
    err = _to_text(request.args.get("err", ""))
    selected = request.args.get("c", "0")
    try:
        selected_idx = int(selected)
    except ValueError:
        selected_idx = 0
    selected_idx = max(0, min(selected_idx, len(companies) - 1))

    if request.method == "POST":
        post_idx = int(_to_float(request.form.get("company_idx", selected_idx)))
        post_idx = max(0, min(post_idx, len(companies) - 1))
        company = companies[post_idx]
        company["name"] = _to_text(request.form.get("company_name", company["name"])) or company["name"]
        row_count = int(_to_float(request.form.get("row_count", len(company["issues"]) or INITIAL_ISSUE_ROWS)))
        row_count = max(INITIAL_ISSUE_ROWS, min(row_count, MAX_ISSUES_PER_COMPANY))
        if len(company["issues"]) < row_count:
            company["issues"].extend(blank_issue() for _ in range(row_count - len(company["issues"])))

        for row_idx in range(row_count):
            issue = company["issues"][row_idx]
            issue["desc"] = _to_text(request.form.get(f"desc_{row_idx}", ""))
            for _, code in FACTOR_FIELDS:
                posted_value = _to_text(request.form.get(f"{code}_{row_idx}", ""))
                raw_value = _to_text(request.form.get(f"{code}_{row_idx}_raw", ""))
                raw_ids = _split_option_ids(raw_value)
                if raw_ids and (posted_value == "" or posted_value in raw_ids):
                    issue[code] = _join_option_ids(raw_ids)
                else:
                    issue[code] = posted_value

        save_state(state)
        return redirect(url_for("portrait.index", c=post_idx, msg="当前企业录入内容已保存"))

    selected_company = companies[selected_idx]
    selected_metrics = calc_company_metrics(selected_company, SCORE_OPTION_LOOKUP, FACTOR_FIELDS)
    display_rows = min(MAX_ISSUES_PER_COMPANY, max(INITIAL_ISSUE_ROWS, len(selected_company["issues"])))
    company_nav = []
    for idx, company in enumerate(companies):
        metric = calc_company_metrics(company, SCORE_OPTION_LOOKUP, FACTOR_FIELDS)
        company_nav.append({"index": idx, "name": company["name"], "hazard_count": metric["hazard_count"]})

    nav_items = [item for item in company_nav if _to_text(item["name"]) or item["hazard_count"] > 0]
    history_count = len(list_import_histories(limit=200))
    has_imported_companies = count_active_companies(state) > 0
    use_company_selector = len(nav_items) > 10

    return render_template(
        "index.html",
        companies=companies,
        nav_items=nav_items,
        selected_idx=selected_idx,
        selected_company=selected_company,
        display_rows=display_rows,
        factor_fields=FACTOR_FIELDS,
        options_by_code=SCORE_OPTIONS_BY_CODE,
        option_display_map={key: value.get("display", key) for key, value in SCORE_OPTION_LOOKUP.items()},
        selected_metrics=selected_metrics,
        history_count=history_count,
        has_imported_companies=has_imported_companies,
        use_company_selector=use_company_selector,
        msg=msg,
        err=err,
    )


@portrait_bp.route("/import_excel", methods=["POST"])
def import_excel():
    if INIT_ERROR:
        return render_init_error()

    uploads = [upload for upload in request.files.getlist("import_file") if upload and _to_text(upload.filename)]
    if not uploads:
        return redirect(url_for("portrait.index", err="请选择需要导入的 Excel 文件"))

    current_state = load_state(DEFAULT_COMPANY_NAMES)
    merged_state = copy.deepcopy(current_state)
    history_payloads = []
    imported_file_count = 0
    total_summary = {
        "company_count": 0,
        "row_count": 0,
        "mapped_cells": 0,
        "details": [],
        "added_count": 0,
        "renamed_count": 0,
    }

    for upload in uploads:
        try:
            upload.stream.seek(0)
            upload_bytes = upload.stream.read()
            upload.stream.seek(0)
        except Exception:
            upload_bytes = b""

        try:
            imported_companies, summary = parse_company_import_workbook(upload, IMPORT_MATCH_CACHE)
        except Exception as exc:
            return redirect(url_for("portrait.index", err=f"导入失败：{upload.filename}，原因：{exc}"))

        if not imported_companies:
            return redirect(url_for("portrait.index", err=f"文件 {upload.filename} 未识别到可导入的数据，请检查表头和模板格式"))

        merged_state, merge_stats = merge_imported_companies(merged_state, imported_companies)
        summary = dict(summary)
        summary["added_count"] = merge_stats["added_count"]
        summary["renamed_count"] = merge_stats["renamed_count"]
        summary["active_company_count"] = merge_stats["active_after"]

        history_payloads.append((upload.filename, upload_bytes, copy.deepcopy(merged_state), summary))
        imported_file_count += 1
        total_summary["company_count"] += int(summary.get("company_count", 0) or 0)
        total_summary["row_count"] += int(summary.get("row_count", 0) or 0)
        total_summary["mapped_cells"] += int(summary.get("mapped_cells", 0) or 0)
        total_summary["added_count"] += int(summary.get("added_count", 0) or 0)
        total_summary["renamed_count"] += int(summary.get("renamed_count", 0) or 0)
        total_summary["details"].extend(summary.get("details", []))

    save_state(merged_state)

    history_saved_count = 0
    for filename, upload_bytes, state_snapshot, summary in history_payloads:
        try:
            create_import_history(filename, upload_bytes, state_snapshot, summary)
            history_saved_count += 1
        except Exception:
            continue

    active_company_count = count_active_companies(merged_state)
    detail_text = "；".join([f"{detail['sheet']}:{detail['rows']}条" for detail in total_summary.get("details", [])[:10]])
    msg = (
        f"已追加导入 {imported_file_count} 个文件，"
        f"新增 {total_summary['added_count']} 家企业，"
        f"重名企业自动标注 {total_summary['renamed_count']} 家，"
        f"累计识别 {total_summary['row_count']} 条隐患、{total_summary['mapped_cells']} 个扣分项，"
        f"当前可参与排名企业共 {active_company_count} 家"
    )
    if detail_text:
        msg = f"{msg}；{detail_text}"
    if history_saved_count == imported_file_count:
        msg = f"{msg}；导入历史已全部归档"
    elif history_saved_count > 0:
        msg = f"{msg}；导入历史已归档 {history_saved_count}/{imported_file_count} 个文件"
    else:
        msg = f"{msg}；当前数据已追加，但导入历史归档失败"

    return redirect(url_for("portrait.index", c=0, msg=msg))


@portrait_bp.route("/download_template")
def download_template():
    template_path = find_import_template_workbook()
    if template_path is None:
        return Response("template workbook not found", status=404, mimetype="text/plain; charset=utf-8")
    return send_file(
        template_path,
        as_attachment=True,
        download_name="表格模板格式.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@portrait_bp.route("/history")
def history():
    if INIT_ERROR:
        return render_init_error()
    current_user = get_current_user() or {}
    history_rows = list_import_histories()
    msg = _to_text(request.args.get("msg", ""))
    err = _to_text(request.args.get("err", ""))
    return render_template("history.html", history_rows=history_rows, current_user=current_user, msg=msg, err=err)


@portrait_bp.route("/history/<int:history_id>")
def history_detail(history_id: int):
    if INIT_ERROR:
        return render_init_error()
    current_user = get_current_user() or {}
    entry = get_import_history(history_id)
    if not entry:
        abort(404)
    company_rows = _history_company_rows(entry.get("snapshot") or {})
    return render_template(
        "history_detail.html",
        entry=entry,
        company_rows=company_rows,
        current_user=current_user,
    )


@portrait_bp.route("/history/<int:history_id>/restore", methods=["POST"])
def restore_history(history_id: int):
    if INIT_ERROR:
        return render_init_error()
    entry = get_import_history(history_id)
    if not entry or not isinstance(entry.get("snapshot"), dict):
        abort(404)
    save_state(entry["snapshot"])
    return redirect(url_for("portrait.index", msg=f"已恢复历史导入记录 #{history_id} 到当前录入区"))


@portrait_bp.route("/history/<int:history_id>/download")
def download_history_file(history_id: int):
    entry = get_import_history(history_id)
    if not entry:
        abort(404)
    storage_path = entry.get("storage_path")
    if not storage_path or not storage_path.exists() or not storage_path.is_file():
        abort(404)
    return send_file(
        storage_path,
        as_attachment=True,
        download_name=entry.get("source_filename") or storage_path.name,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@portrait_bp.route("/history/<int:history_id>/delete", methods=["POST"])
def delete_history(history_id: int):
    if INIT_ERROR:
        return render_init_error()
    if not delete_import_history(history_id):
        return redirect(url_for("portrait.history", err=f"未找到历史记录 #{history_id}"))
    return redirect(url_for("portrait.history", msg=f"已删除历史记录 #{history_id}"))


@portrait_bp.route("/ranking")
def ranking():
    if INIT_ERROR:
        return render_init_error()

    state = load_state(DEFAULT_COMPANY_NAMES)
    rank_rows, excluded_rows = topsis_rank(
        state["companies"],
        SCORE_OPTION_LOOKUP,
        FACTOR_FIELDS,
        QUAL_WEIGHTS,
        FACTOR_CODE_TO_LABEL,
    )
    company_heatmap_rows = build_company_heatmap_rows(
        state["companies"],
        rank_rows,
        SCORE_OPTION_LOOKUP,
        FACTOR_FIELDS,
    )

    requested_focus = _to_text(request.args.get("focus", ""))
    focus_company_index = None
    if requested_focus:
        try:
            candidate_focus = int(requested_focus)
        except ValueError:
            candidate_focus = None
        if candidate_focus is not None and any(row["company_index"] == candidate_focus for row in company_heatmap_rows):
            focus_company_index = candidate_focus

    if focus_company_index is None and company_heatmap_rows:
        focus_company_index = company_heatmap_rows[0]["company_index"]

    for row in company_heatmap_rows:
        row["is_focus"] = row["company_index"] == focus_company_index
        row["focus_url"] = url_for("portrait.ranking", focus=row["company_index"])

    focus_company_summary = None
    focus_issue_heatmap_rows = []
    if focus_company_index is not None and 0 <= focus_company_index < len(state["companies"]):
        focus_company_summary = next(
            (row for row in company_heatmap_rows if row["company_index"] == focus_company_index),
            None,
        )
        focus_issue_heatmap_rows = build_issue_heatmap_rows(
            state["companies"][focus_company_index],
            SCORE_OPTION_LOOKUP,
            FACTOR_FIELDS,
        )

    return render_template(
        "ranking.html",
        rank_rows=rank_rows,
        excluded_rows=excluded_rows,
        factor_fields=FACTOR_FIELDS,
        company_heatmap_rows=company_heatmap_rows,
        focus_company_index=focus_company_index,
        focus_company_summary=focus_company_summary,
        focus_issue_heatmap_rows=focus_issue_heatmap_rows,
    )


@portrait_bp.route("/reset", methods=["POST"])
def reset():
    if INIT_ERROR:
        return render_init_error()
    save_state(build_empty_state())
    return redirect(url_for("portrait.index", msg="当前录入区已重置，之前追加导入的当前数据已清空，导入历史仍然保留"))


@portrait_bp.route("/diag")
def diag():
    return {
        "ok": not bool(INIT_ERROR),
        "score_workbook": INIT_INFO.get("score_workbook", ""),
        "company_workbook": INIT_INFO.get("company_workbook", ""),
        "error": INIT_ERROR,
    }


@portrait_bp.route("/ping")
def ping():
    return {"ok": True}


@portrait_bp.route("/favicon.ico")
def favicon():
    return Response(status=204)


if __name__ == "__main__":
    debug_app = Flask(__name__)
    debug_app.register_blueprint(portrait_bp, url_prefix="/portrait")
    debug_app.run(host="0.0.0.0", port=5080, debug=False, use_reloader=False)
