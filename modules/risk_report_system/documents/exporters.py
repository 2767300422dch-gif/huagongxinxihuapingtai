import datetime
import json
from urllib.parse import quote

from flask import make_response, send_file


def _to_jsonable(value):
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.isoformat()
    return value


def build_json_download_response(report, content, report_id):
    report_out = {key: _to_jsonable(value) for key, value in report.items()}
    payload = {"report": report_out, "content": content}

    report_name = report.get("report_name") or "report"
    filename_utf8 = f"{report_name}_{report_id}.json"
    filename_safe = f"report_{report_id}.json"
    disposition = f"attachment; filename=\"{filename_safe}\"; filename*=UTF-8''{quote(filename_utf8)}"

    body = json.dumps(payload, ensure_ascii=False, indent=2)
    response = make_response(body)
    response.headers["Content-Type"] = "application/json; charset=utf-8"
    response.headers["Content-Disposition"] = disposition
    return response


def build_docx_download_response(buffer, report_name, report_id):
    filename = f"{report_name or 'report'}_{report_id}.docx"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
