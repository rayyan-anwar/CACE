# Copyright (c) 2026 Rayyan Anwar
"""Guard the free-only product policy against accidental commerce UI regressions."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class FreeOnlyPolicyTests(unittest.TestCase):
    def test_public_website_has_no_pricing_navigation_or_page(self):
        html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("pricing.html", html.lower())
        self.assertNotIn("plans & licensing", html.lower())
        self.assertFalse((ROOT / "web" / "pricing.html").exists())
        self.assertFalse((ROOT / "web" / "pricing.css").exists())

    def test_local_dashboard_has_no_paid_plan_screen(self):
        dashboard = (ROOT / "dashboard" / "ui.py").read_text(encoding="utf-8")
        self.assertNotIn("Plans & Licensing", dashboard)
        self.assertNotIn("price_inr", dashboard)
        self.assertNotIn("paid activation", dashboard.lower())

    def test_repository_policy_states_free_only(self):
        policy = (ROOT / "docs" / "LICENSING.md").read_text(encoding="utf-8").lower()
        self.assertIn("free to use", policy)
        self.assertIn("no payment", policy)
        self.assertNotIn("₹499", policy)
        self.assertNotIn("₹999", policy)

    def test_paid_plan_catalogue_is_removed(self):
        self.assertFalse((ROOT / "core" / "plans.py").exists())
        self.assertFalse((ROOT / "tests" / "test_plans.py").exists())


if __name__ == "__main__":
    unittest.main()
