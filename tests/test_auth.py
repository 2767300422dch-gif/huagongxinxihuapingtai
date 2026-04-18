import unittest

from flask import Flask

from core.auth import (
    clear_current_user_session,
    get_current_role_names,
    get_current_user,
    mirror_current_user_session,
    sanitize_next_url,
    verify_platform_password,
)


class AuthHelpersTestCase(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["SECRET_KEY"] = "test-secret"

    def test_sanitize_next_url(self):
        self.assertEqual(sanitize_next_url("/dashboard"), "/dashboard")
        self.assertEqual(sanitize_next_url("https://example.com"), "")
        self.assertEqual(sanitize_next_url("//evil.example.com"), "")
        self.assertEqual(sanitize_next_url(None), "")

    def test_mirror_and_clear_current_user_session(self):
        current_user = {
            "id": 7,
            "user_code": "SYSU_7",
            "display_name": "测试用户",
            "mobile": "13800138000",
            "org_id": 2,
            "org_code": "ORG_001",
            "org_name": "测试机构",
            "role_codes": ["platform_sys_admin"],
            "user_type": "platform",
        }

        with self.app.test_request_context("/"):
            mirror_current_user_session(current_user, ["平台系统管理员"])
            self.assertEqual(get_current_user()["id"], 7)
            self.assertEqual(get_current_role_names(), ["平台系统管理员"])

            clear_current_user_session()
            self.assertIsNone(get_current_user())
            self.assertEqual(get_current_role_names(), [])

    def test_verify_platform_password_plain(self):
        self.assertTrue(verify_platform_password("Abc123", "{legacy_plain}Abc123"))
        self.assertFalse(verify_platform_password("Abc123", "{legacy_plain}Abc124"))


if __name__ == "__main__":
    unittest.main()
