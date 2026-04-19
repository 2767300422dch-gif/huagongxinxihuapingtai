import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from app import create_application


class AppRoutesTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_application()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def _login_session(self):
        with self.client.session_transaction() as sess:
            sess["current_user"] = {
                "id": 1,
                "user_code": "SYSU_1",
                "display_name": "测试管理员",
                "mobile": "13800138000",
                "org_id": 1,
                "org_code": "ORG001",
                "org_name": "测试组织",
                "role_codes": ["platform_sys_admin"],
                "user_type": "platform",
            }
            sess["platform_logged_in"] = True
            sess["platform_role_names"] = ["平台系统管理员"]

    def test_login_page_accessible(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("华工智慧AI平台", body)
        self.assertIn("账号登录", body)
        self.assertIn('name="phone"', body)

    def test_dashboard_requires_login(self):
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 302)

        location = response.headers["Location"]
        parsed = urlparse(location)
        query = parse_qs(parsed.query)
        self.assertEqual(parsed.path, "/")
        self.assertEqual(query.get("next"), ["/dashboard"])

    def test_dashboard_after_login(self):
        self._login_session()
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("华工智慧AI平台", body)
        self.assertIn("/risk-report/", body)
        self.assertIn("/contract-review/", body)
        self.assertIn("/training-agent-matrix/", body)
        self.assertIn("/inspect/", body)
        self.assertIn("FUTURE SLOT", body)
        self.assertIn("模块 7（预留）", body)

    def test_contract_review_page_after_login(self):
        self._login_session()
        response = self.client.get("/contract-review/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("CONTRACT REVIEW", response.get_data(as_text=True))

    def test_risk_report_entry_redirects_to_default_product(self):
        self._login_session()
        with patch("modules.risk_report_system.app.bootstrap_platform_session"):
            response = self.client.get("/risk-report/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.headers["Location"]).path, "/product/risk_control")

    def test_inspect_page_after_login(self):
        self._login_session()
        scope = {
            "status": "ok",
            "level": "all",
            "project_org_ids": [],
            "upload_project_org_ids": [],
            "default_project_org_id": None,
            "message": "",
        }
        with patch("modules.inspect_center.app._scope_context", return_value=(scope, [], [], None)), patch(
            "modules.inspect_center.app.list_reports_for_scope",
            return_value=[],
        ):
            response = self.client.get("/inspect/")
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("Inspect Center", body)
        self.assertIn("/inspect/reports/new", body)


if __name__ == "__main__":
    unittest.main()
