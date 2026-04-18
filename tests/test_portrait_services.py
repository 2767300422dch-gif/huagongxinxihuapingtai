import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.anquanhuaxiang.services.excel_parser import _select_options_from_text, build_import_match_cache
from modules.anquanhuaxiang.services.metrics import (
    build_company_heatmap_rows,
    build_issue_heatmap_rows,
    calc_company_metrics,
    topsis_rank,
)
from modules.anquanhuaxiang.services.state_store import (
    blank_issue,
    build_empty_state,
    count_active_companies,
    load_state,
    merge_imported_companies,
    save_state,
)


FACTOR_FIELDS = [("人", "ren"), ("机", "ji"), ("环", "huan"), ("管", "guan")]
QUAL_WEIGHTS = {"ren": 0.12, "ji": 0.36, "huan": 0.05, "guan": 0.47}
FACTOR_CODE_TO_LABEL = {"ren": "人", "ji": "机", "huan": "环", "guan": "管"}


class PortraitServicesTestCase(unittest.TestCase):
    def test_calc_company_metrics_counts_multi_select(self):
        company = {
            "name": "企业A",
            "issues": [
                {"desc": "隐患1", "ren": "ren|x", "ji": "", "huan": "", "guan": "guan|y||guan|z"},
                blank_issue(),
            ],
        }
        option_lookup = {
            "ren|x": {"score": 1},
            "guan|y": {"score": 2},
            "guan|z": {"score": 3},
        }
        metrics = calc_company_metrics(company, option_lookup, FACTOR_FIELDS)
        self.assertEqual(metrics["hazard_count"], 1)
        self.assertEqual(metrics["risk_count"], 3)
        self.assertEqual(metrics["danger_degree"], 6.0)

    def test_topsis_rank_excludes_empty_company(self):
        companies = [
            {"name": "", "issues": [blank_issue()]},
            {"name": "企业B", "issues": [{"desc": "隐患", "ren": "ren|a", "ji": "", "huan": "", "guan": ""}]},
        ]
        option_lookup = {"ren|a": {"score": 1}}
        rows, excluded = topsis_rank(companies, option_lookup, FACTOR_FIELDS, QUAL_WEIGHTS, FACTOR_CODE_TO_LABEL)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["company_name"], "企业B")
        self.assertEqual(len(excluded), 1)

    def test_state_store_round_trip_uses_database(self):
        db_rows = {}

        def fake_query_one(sql, params=None):
            if "FROM portrait_workspace_states" not in sql:
                return None
            user_id = int(params[0])
            row = db_rows.get(user_id)
            if not row:
                return None
            return {"state_json": row["state_json"]}

        def fake_execute(sql, params=None):
            normalized_sql = " ".join(sql.split())
            if "CREATE TABLE IF NOT EXISTS portrait_workspace_states" in normalized_sql:
                return (0, 0)
            if "INSERT INTO portrait_workspace_states" in normalized_sql:
                user_id, state_json, active_company_count = params
                db_rows[int(user_id)] = {
                    "state_json": state_json,
                    "active_company_count": int(active_company_count),
                }
                return (1, 1)
            raise AssertionError(f"unexpected SQL: {sql}")

        with patch("modules.anquanhuaxiang.services.state_store._STATE_SCHEMA_READY", False), patch(
            "modules.anquanhuaxiang.services.state_store.get_current_user",
            return_value={"id": 7},
        ), patch(
            "modules.anquanhuaxiang.services.state_store.query_one",
            side_effect=fake_query_one,
        ), patch(
            "modules.anquanhuaxiang.services.state_store.execute",
            side_effect=fake_execute,
        ):
            state = build_empty_state()
            state["companies"][0]["name"] = "测试企业"
            state["companies"][0]["issues"][0]["desc"] = "测试隐患"
            save_state(state)
            loaded = load_state(["测试企业"] + [f"企业{i}" for i in range(2, 11)])

        self.assertEqual(loaded["companies"][0]["name"], "测试企业")
        self.assertEqual(loaded["companies"][0]["issues"][0]["desc"], "测试隐患")
        self.assertEqual(db_rows[7]["active_company_count"], 1)

    def test_state_store_migrates_legacy_json_into_database(self):
        db_rows = {}

        def fake_query_one(sql, params=None):
            if "FROM portrait_workspace_states" not in sql:
                return None
            user_id = int(params[0])
            row = db_rows.get(user_id)
            if not row:
                return None
            return {"state_json": row["state_json"]}

        def fake_execute(sql, params=None):
            normalized_sql = " ".join(sql.split())
            if "CREATE TABLE IF NOT EXISTS portrait_workspace_states" in normalized_sql:
                return (0, 0)
            if "INSERT INTO portrait_workspace_states" in normalized_sql:
                user_id, state_json, active_company_count = params
                db_rows[int(user_id)] = {
                    "state_json": state_json,
                    "active_company_count": int(active_company_count),
                }
                return (1, 1)
            raise AssertionError(f"unexpected SQL: {sql}")

        with tempfile.TemporaryDirectory() as temp_dir:
            legacy_path = Path(temp_dir) / "company_state.json"
            legacy_path.write_text(
                json.dumps(
                    {
                        "companies": [
                            {
                                "name": "迁移企业",
                                "issues": [{"desc": "迁移隐患", "ren": "", "ji": "", "huan": "", "guan": ""}],
                            }
                        ]
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            with patch("modules.anquanhuaxiang.services.state_store._STATE_SCHEMA_READY", False), patch(
                "modules.anquanhuaxiang.services.state_store.get_current_user",
                return_value={"id": 3},
            ), patch(
                "modules.anquanhuaxiang.services.state_store.query_one",
                side_effect=fake_query_one,
            ), patch(
                "modules.anquanhuaxiang.services.state_store.execute",
                side_effect=fake_execute,
            ), patch(
                "modules.anquanhuaxiang.services.state_store._legacy_state_candidates",
                return_value=[legacy_path],
            ):
                loaded = load_state(["迁移企业"] + [f"企业{i}" for i in range(2, 11)])

        self.assertEqual(loaded["companies"][0]["name"], "迁移企业")
        self.assertEqual(loaded["companies"][0]["issues"][0]["desc"], "迁移隐患")
        self.assertIn(3, db_rows)

    def test_merge_imported_companies_appends_new_company(self):
        base_state = build_empty_state()
        base_state["companies"][0]["name"] = "企业A"
        base_state["companies"][0]["issues"][0]["desc"] = "原始隐患"

        merged_state, stats = merge_imported_companies(
            base_state,
            [
                {
                    "name": "企业B",
                    "issues": [{"desc": "新增隐患", "ren": "", "ji": "", "huan": "", "guan": ""}],
                }
            ],
        )

        active_names = [company["name"] for company in merged_state["companies"] if company["name"]]
        self.assertEqual(active_names[:2], ["企业A", "企业B"])
        self.assertEqual(stats["added_count"], 1)
        self.assertEqual(stats["renamed_count"], 0)
        self.assertEqual(count_active_companies(merged_state), 2)

    def test_merge_imported_companies_keeps_duplicates_and_adds_suffixes(self):
        base_state = build_empty_state()
        base_state["companies"][0]["name"] = "企业A"
        base_state["companies"][0]["issues"][0]["desc"] = "旧隐患"

        merged_state, stats = merge_imported_companies(
            base_state,
            [
                {
                    "name": "企业A",
                    "issues": [{"desc": "新隐患", "ren": "", "ji": "", "huan": "", "guan": ""}],
                },
                {
                    "name": "企业A",
                    "issues": [{"desc": "新隐患", "ren": "", "ji": "", "huan": "", "guan": ""}],
                },
            ],
        )

        active_companies = [company for company in merged_state["companies"] if company["name"]]
        active_names = [company["name"] for company in active_companies]
        self.assertEqual(active_names[:3], ["企业A", "企业A1", "企业A2"])
        self.assertEqual(active_companies[1]["issues"][0]["desc"], "新隐患")
        self.assertEqual(active_companies[2]["issues"][0]["desc"], "新隐患")
        self.assertEqual(stats["added_count"], 2)
        self.assertEqual(stats["renamed_count"], 2)

    def test_heatmap_helpers_build_company_and_issue_rows(self):
        companies = [
            {
                "name": "企业A",
                "issues": [{"desc": "隐患1", "ren": "ren|a", "ji": "", "huan": "", "guan": "guan|a"}],
            }
        ]
        rank_rows = [
            {
                "company_index": 0,
                "company_name": "企业A",
                "rank": 1,
                "hazard_count": 1,
                "danger_degree": 5.0,
                "risk_count": 2,
            }
        ]
        option_lookup = {
            "ren|a": {"score": 2},
            "guan|a": {"score": 3},
        }

        company_heatmap_rows = build_company_heatmap_rows(companies, rank_rows, option_lookup, FACTOR_FIELDS)
        issue_heatmap_rows = build_issue_heatmap_rows(companies[0], option_lookup, FACTOR_FIELDS)

        self.assertEqual(company_heatmap_rows[0]["cells"][0]["score"], 2.0)
        self.assertTrue(company_heatmap_rows[0]["cells"][0]["alpha"] > 0)
        self.assertEqual(issue_heatmap_rows[0]["issue_desc"], "隐患1")
        self.assertEqual(issue_heatmap_rows[0]["cells"][3]["score"], 3.0)

    def test_import_matching_prefers_single_exact_option(self):
        cache = build_import_match_cache(
            {
                "ji": [
                    {"id": "ji|防护不当|防护罩未在适应位置", "category": "防护不当", "content": "防护罩未在适应位置", "score": 5},
                    {"id": "ji|防护不当|电气装置带电部分裸露", "category": "防护不当", "content": "电气装置带电部分裸露", "score": 5},
                    {"id": "ji|电危害|带电部位裸露", "category": "电危害", "content": "带电部位裸露", "score": 5},
                    {"id": "ji|电危害|漏电", "category": "电危害", "content": "漏电", "score": 5},
                ]
            }
        )

        option_ids = _select_options_from_text("电气装置带电部分裸露", "ji", cache)
        self.assertEqual(option_ids, ["ji|防护不当|电气装置带电部分裸露"])

    def test_import_matching_uses_category_default_instead_of_all_entries(self):
        cache = build_import_match_cache(
            {
                "guan": [
                    {"id": "guan|制度|全员安全责任制不完善", "category": "制度", "content": "全员安全责任制不完善", "score": 5},
                    {"id": "guan|制度|安全管理制度不完善", "category": "制度", "content": "安全管理制度不完善", "score": 10},
                    {"id": "guan|制度|操作规程和方案缺失", "category": "制度", "content": "操作规程和方案缺失", "score": 3},
                ]
            }
        )

        option_ids = _select_options_from_text("制度", "guan", cache)
        self.assertEqual(option_ids, ["guan|制度|安全管理制度不完善"])


if __name__ == "__main__":
    unittest.main()
