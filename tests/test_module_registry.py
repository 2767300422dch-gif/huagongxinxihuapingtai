import unittest

from core.module_registry import get_accessible_modules, get_module, resolve_module_by_path
from core.paths import ensure_runtime_layout


class ModuleRegistryTestCase(unittest.TestCase):
    def test_resolve_module_by_path(self):
        self.assertEqual(resolve_module_by_path("/risk-report/home").slug, "risk-report")
        self.assertEqual(resolve_module_by_path("/portrait/").slug, "portrait")
        self.assertEqual(resolve_module_by_path("/inspect/reports/1").slug, "inspect")
        self.assertIsNone(resolve_module_by_path("/not-found"))

    def test_accessible_modules(self):
        modules = get_accessible_modules(["platform_sys_admin"])
        self.assertGreaterEqual(len(modules), 5)
        self.assertEqual(get_module("risk-report").entry_endpoint, "risk_report.index")
        self.assertIn("inspect", [module.slug for module in modules])

    def test_runtime_layout_exists(self):
        layout = ensure_runtime_layout()
        self.assertTrue(layout["runtime"].exists())
        self.assertTrue(layout["uploads"].exists())
        self.assertTrue(layout["state"].exists())


if __name__ == "__main__":
    unittest.main()
