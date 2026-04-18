import unittest
from unittest.mock import patch

from flask import Flask

from modules.inspect_center.app import _parse_report_date, _resolve_auto_project_name, _validate_form


class InspectFormTestCase(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["SECRET_KEY"] = "test-secret"

    def test_parse_report_date_accepts_manual_input_formats(self):
        self.assertEqual(_parse_report_date("2026-04-11"), "2026-04-11")
        self.assertEqual(_parse_report_date("2026/4/11"), "2026-04-11")
        self.assertEqual(_parse_report_date("2026年4月11日"), "2026-04-11")
        self.assertEqual(_parse_report_date("20260411"), "2026-04-11")
        self.assertIsNone(_parse_report_date("2026-99-11"))

    def test_validate_form_uses_bound_project_for_teacher(self):
        scope = {
            "status": "ok",
            "level": "self",
            "project_org_ids": [501],
            "upload_project_org_ids": [501],
            "default_project_org_id": 501,
        }
        current_user = {"id": 18}

        with self.app.test_request_context(
            "/inspect/reports/new",
            method="POST",
            data={
                "report_title": "浦江巡检报告",
                "report_date": "2026/4/11",
                "inspect_type": "日常检查",
                "summary_text": "现场检查备注",
            },
        ):
            with patch(
                "modules.inspect_center.app.get_project_department",
                return_value={"id": 501, "parent_org_id": 285},
            ):
                payload, error = _validate_form(current_user, scope, [])

        self.assertIsNone(error)
        self.assertEqual(payload["project_org_id"], 501)
        self.assertEqual(payload["owner_org_id"], 285)
        self.assertEqual(payload["inspector_user_id"], 18)

    def test_validate_form_uses_teacher_project_for_admin(self):
        scope = {"status": "ok", "level": "all", "project_org_ids": [], "upload_project_org_ids": []}
        current_user = {"id": 1}
        teacher_options = [{"id": 18, "org_id": 502, "org_name": "浦江检查项目部"}]

        with self.app.test_request_context(
            "/inspect/reports/new",
            method="POST",
            data={
                "report_title": "检查日报",
                "report_date": "2026年4月11日",
                "inspect_type": "专项检查",
                "summary_text": "检查备注",
                "inspector_user_id": "18",
            },
        ):
            with patch(
                "modules.inspect_center.app.get_project_department",
                return_value={"id": 502, "parent_org_id": 285},
            ):
                payload, error = _validate_form(current_user, scope, teacher_options)

        self.assertIsNone(error)
        self.assertEqual(payload["project_org_id"], 502)
        self.assertEqual(payload["owner_org_id"], 285)
        self.assertEqual(payload["inspector_user_id"], 18)

    def test_resolve_auto_project_name_uses_teacher_binding(self):
        scope = {"status": "ok", "level": "all"}
        teacher_options = [{"id": 18, "org_id": 502, "org_name": "浦江检查项目部"}]

        with self.app.test_request_context(
            "/inspect/reports/new",
            method="POST",
            data={"inspector_user_id": "18"},
        ):
            project_name = _resolve_auto_project_name(scope, [], teacher_options)

        self.assertEqual(project_name, "浦江检查项目部")


if __name__ == "__main__":
    unittest.main()
