import unittest

from modules.inspect_center.scope import (
    build_scope_decision,
    can_delete_report,
    can_download_report,
    can_edit_report,
    can_upload,
    can_view_report,
)


class InspectScopeTestCase(unittest.TestCase):
    def test_admin_scope_is_all(self):
        scope = build_scope_decision({"id": 1, "role_codes": ["platform_sys_admin"]}, [])

        self.assertEqual(scope["status"], "ok")
        self.assertEqual(scope["level"], "all")
        self.assertTrue(can_upload(scope))

    def test_teacher_without_project_binding_is_invalid(self):
        scope = build_scope_decision(
            {"id": 18, "role_codes": ["inspection_teacher"]},
            [{"org_id": 285, "org_type": "department"}],
        )

        self.assertEqual(scope["status"], "invalid")
        self.assertIn("未绑定项目部", scope["message"])

    def test_project_manager_scope_uses_project_departments(self):
        scope = build_scope_decision(
            {"id": 14, "role_codes": ["project_manager"]},
            [
                {"org_id": 501, "org_type": "project_department", "relation_type": "project_manager"},
                {"org_id": 502, "org_type": "project_department", "relation_type": "project_manager"},
                {"org_id": 503, "org_type": "project_department", "relation_type": "employee"},
            ],
        )

        self.assertEqual(scope["status"], "ok")
        self.assertEqual(scope["level"], "project")
        self.assertEqual(scope["project_org_ids"], [501, 502])
        self.assertFalse(can_upload(scope))

    def test_company_scope_resolves_descendant_projects(self):
        scope = build_scope_decision(
            {"id": 13, "role_codes": ["company_executive"], "org_id": 285},
            [{"org_id": 285, "org_type": "department"}],
            descendant_resolver=lambda base_org_ids: [601, 602],
        )

        self.assertEqual(scope["status"], "ok")
        self.assertEqual(scope["level"], "company")
        self.assertEqual(scope["project_org_ids"], [601, 602])

    def test_report_permissions_follow_scope_level(self):
        teacher_scope = {
            "status": "ok",
            "level": "self",
            "project_org_ids": [501],
            "upload_project_org_ids": [501],
        }
        teacher_user = {"id": 18}
        own_report = {"project_org_id": 501, "uploaded_by_user_id": 18, "inspector_user_id": 18}
        other_report = {"project_org_id": 501, "uploaded_by_user_id": 19, "inspector_user_id": 19}

        self.assertTrue(can_view_report(teacher_scope, teacher_user, own_report))
        self.assertTrue(can_edit_report(teacher_scope, teacher_user, own_report))
        self.assertTrue(can_delete_report(teacher_scope, teacher_user, own_report))
        self.assertTrue(can_download_report(teacher_scope, teacher_user, own_report))
        self.assertFalse(can_view_report(teacher_scope, teacher_user, other_report))

        company_scope = {
            "status": "ok",
            "level": "company",
            "project_org_ids": [501, 502],
            "upload_project_org_ids": [],
        }
        executive_user = {"id": 13}

        self.assertTrue(can_view_report(company_scope, executive_user, other_report))
        self.assertTrue(can_download_report(company_scope, executive_user, other_report))
        self.assertFalse(can_edit_report(company_scope, executive_user, other_report))
        self.assertFalse(can_delete_report(company_scope, executive_user, other_report))


if __name__ == "__main__":
    unittest.main()
