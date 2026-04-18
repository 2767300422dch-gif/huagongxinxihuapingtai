import io
import unittest
from unittest.mock import patch

from app import create_application
from modules.anquanhuaxiang.services.state_store import build_empty_state


class PortraitHistoryRoutesTestCase(unittest.TestCase):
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

    def test_history_page_renders_import_rows_and_delete_action(self):
        self._login_session()
        with patch(
            "modules.anquanhuaxiang.app.list_import_histories",
            return_value=[
                {
                    "id": 9,
                    "created_at": "2026-04-09 10:00:00",
                    "source_filename": "demo.xlsx",
                    "company_count": 10,
                    "row_count": 88,
                    "mapped_cells": 240,
                    "company_preview": ["企业A", "企业B"],
                    "company_preview_more": 1,
                }
            ],
        ):
            response = self.client.get("/portrait/history?msg=已删除")

        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("安全画像导入历史", body)
        self.assertIn("demo.xlsx", body)
        self.assertIn("下载原文件", body)
        self.assertIn("删除", body)
        self.assertIn("已删除", body)

    def test_index_shows_initial_action_labels_without_save_button(self):
        self._login_session()
        empty_state = build_empty_state()
        with patch("modules.anquanhuaxiang.app.load_state", return_value=empty_state), patch(
            "modules.anquanhuaxiang.app.list_import_histories",
            return_value=[],
        ):
            response = self.client.get("/portrait/")

        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("导入系统", body)
        self.assertIn("查看画像", body)
        self.assertIn("查看导入历史", body)
        self.assertIn("重置数据", body)
        self.assertNotIn("导入并追加", body)
        self.assertNotIn("保存当前企业", body)

    def test_index_shows_append_label_when_current_companies_exist(self):
        self._login_session()
        state = build_empty_state()
        state["companies"][0]["name"] = "企业A"
        state["companies"][0]["issues"][0]["desc"] = "隐患"
        with patch("modules.anquanhuaxiang.app.load_state", return_value=state), patch(
            "modules.anquanhuaxiang.app.list_import_histories",
            return_value=[],
        ):
            response = self.client.get("/portrait/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("导入并追加", response.get_data(as_text=True))

    def test_index_uses_scroll_selector_when_companies_exceed_ten(self):
        self._login_session()
        state = build_empty_state(12)
        for index in range(12):
            state["companies"][index]["name"] = f"企业{index + 1}"
            state["companies"][index]["issues"][0]["desc"] = f"隐患{index + 1}"

        with patch("modules.anquanhuaxiang.app.load_state", return_value=state), patch(
            "modules.anquanhuaxiang.app.list_import_histories",
            return_value=[],
        ):
            response = self.client.get("/portrait/")

        body = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('class="company-selector"', body)
        self.assertIn('size="10"', body)
        self.assertIn("当前企业超过 10 家，已切换为滚动选择列表。", body)

    def test_restore_history_writes_current_state(self):
        self._login_session()
        snapshot = {"companies": [{"name": "企业A", "issues": []}]}
        with patch(
            "modules.anquanhuaxiang.app.get_import_history",
            return_value={"id": 9, "snapshot": snapshot},
        ), patch("modules.anquanhuaxiang.app.save_state") as save_state:
            response = self.client.post("/portrait/history/9/restore")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/portrait/", response.headers["Location"])
        save_state.assert_called_once_with(snapshot)

    def test_delete_history_redirects_back_to_history(self):
        self._login_session()
        with patch("modules.anquanhuaxiang.app.delete_import_history", return_value=True):
            response = self.client.post("/portrait/history/9/delete")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/portrait/history?msg=", response.headers["Location"])

    def test_ranking_page_renders_heatmaps(self):
        self._login_session()
        state = {
            "companies": [
                {
                    "name": "企业A",
                    "issues": [
                        {"desc": "隐患A", "ren": "ren|a", "ji": "", "huan": "", "guan": "guan|a"},
                    ],
                },
                {
                    "name": "企业B",
                    "issues": [
                        {"desc": "隐患B", "ren": "", "ji": "ji|a", "huan": "", "guan": ""},
                    ],
                },
            ]
        }
        option_lookup = {
            "ren|a": {"score": 3, "display": "人的因素A"},
            "ji|a": {"score": 2, "display": "机的因素A"},
            "guan|a": {"score": 4, "display": "管的因素A"},
        }

        with patch("modules.anquanhuaxiang.app.load_state", return_value=state), patch(
            "modules.anquanhuaxiang.app.SCORE_OPTION_LOOKUP",
            option_lookup,
        ):
            response = self.client.get("/portrait/ranking")

        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("企业要素热力图", body)
        self.assertIn("隐患热力图", body)
        self.assertIn("当前查看", body)
        self.assertIn("排名结果", body)

    def test_import_excel_appends_multiple_files(self):
        self._login_session()
        base_state = {
            "companies": [
                {"name": "企业A", "issues": [{"desc": "旧隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]}
            ]
        }
        merged_after_first = {
            "companies": [
                {"name": "企业A", "issues": [{"desc": "旧隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]},
                {"name": "企业B", "issues": [{"desc": "B隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]},
            ]
        }
        merged_after_second = {
            "companies": [
                {"name": "企业A", "issues": [{"desc": "旧隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]},
                {"name": "企业B", "issues": [{"desc": "B隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]},
                {"name": "企业C", "issues": [{"desc": "C隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]},
            ]
        }

        with patch("modules.anquanhuaxiang.app.load_state", return_value=base_state), patch(
            "modules.anquanhuaxiang.app.parse_company_import_workbook",
            side_effect=[
                (
                    [{"name": "企业B", "issues": [{"desc": "B隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]}],
                    {"company_count": 1, "row_count": 1, "mapped_cells": 2, "details": [{"sheet": "B", "rows": 1}]},
                ),
                (
                    [{"name": "企业C", "issues": [{"desc": "C隐患", "ren": "", "ji": "", "huan": "", "guan": ""}]}],
                    {"company_count": 1, "row_count": 1, "mapped_cells": 3, "details": [{"sheet": "C", "rows": 1}]},
                ),
            ],
        ), patch(
            "modules.anquanhuaxiang.app.merge_imported_companies",
            side_effect=[
                (merged_after_first, {"added_count": 1, "renamed_count": 0, "active_after": 2}),
                (merged_after_second, {"added_count": 1, "renamed_count": 0, "active_after": 3}),
            ],
        ), patch("modules.anquanhuaxiang.app.save_state") as save_state, patch(
            "modules.anquanhuaxiang.app.create_import_history"
        ) as create_import_history, patch(
            "modules.anquanhuaxiang.app.count_active_companies",
            return_value=3,
        ):
            response = self.client.post(
                "/portrait/import_excel",
                data={
                    "import_file": [
                        (io.BytesIO(b"file-a"), "a.xlsx"),
                        (io.BytesIO(b"file-b"), "b.xlsx"),
                    ]
                },
                content_type="multipart/form-data",
            )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/portrait/", response.headers["Location"])
        save_state.assert_called_once_with(merged_after_second)
        self.assertEqual(create_import_history.call_count, 2)


if __name__ == "__main__":
    unittest.main()
