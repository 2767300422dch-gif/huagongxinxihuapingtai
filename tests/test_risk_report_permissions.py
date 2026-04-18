import unittest
from unittest.mock import patch

from flask import Flask, session

from modules.risk_report_system.repositories.report_repository import annotate_report_ownership
from modules.risk_report_system.services.auth_bridge import bind_owner_filter, get_accessible_owner_ids


class RiskReportPermissionsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["SECRET_KEY"] = "test-secret"

    @patch("modules.risk_report_system.services.auth_bridge.query_all")
    def test_admin_can_access_historical_owner_pool(self, mock_query_all):
        mock_query_all.side_effect = [
            [{"owner_id": 215}, {"owner_id": 216}],
            [{"owner_id": 208}, {"owner_id": 208}, {"owner_id": 301}],
        ]

        with self.app.test_request_context("/"):
            session["user_id"] = 205
            session["current_user"] = {
                "id": 205,
                "role_codes": ["platform_sys_admin"],
            }

            self.assertEqual(get_accessible_owner_ids(), (205, 215, 216, 208, 301))

    @patch("modules.risk_report_system.services.auth_bridge.query_all")
    def test_non_admin_only_sees_self_owner_id(self, mock_query_all):
        with self.app.test_request_context("/"):
            session["user_id"] = 210
            session["current_user"] = {
                "id": 210,
                "role_codes": ["external_personal_user"],
            }

            self.assertEqual(get_accessible_owner_ids(), (210,))
            mock_query_all.assert_not_called()

    def test_bind_owner_filter_expands_owner_clause(self):
        with self.app.test_request_context("/"):
            session["user_id"] = 205
            session["current_user"] = {
                "id": 205,
                "role_codes": ["platform_sys_admin"],
            }

            with patch(
                "modules.risk_report_system.services.auth_bridge.query_all",
                side_effect=[[{"owner_id": 215}], [{"owner_id": 208}]],
            ):
                sql, params = bind_owner_filter(
                    "SELECT * FROM report r JOIN project p ON r.project_id=p.id WHERE r.id=%s AND p.owner_id=%s",
                    (33, 205),
                )

            self.assertIn("p.owner_id IN (%s, %s, %s)", sql)
            self.assertEqual(params, (33, 205, 215, 208))

    @patch("modules.risk_report_system.repositories.report_repository.get_report_ownership_context")
    def test_annotate_report_ownership_labels(self, mock_context):
        mock_context.return_value = {
            "current_owner_id": 205,
            "managed_owner_ids": {215},
            "historical_owner_ids": {301},
            "owner_display_names": {215: "王鸣浩"},
        }

        reports = annotate_report_ownership(
            [
                {"id": 1, "owner_id": 205},
                {"id": 2, "owner_id": 215},
                {"id": 3, "owner_id": 301},
            ]
        )

        self.assertEqual([report["label"] for report in reports], ["本人报告", "他人报告", "历史报告"])
        self.assertEqual(reports[1]["owner_display_name"], "王鸣浩")
        self.assertEqual(reports[0]["owner_display_name"], "")


if __name__ == "__main__":
    unittest.main()
