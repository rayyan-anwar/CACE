# Copyright (c) 2026 Rayyan Anwar
import unittest
from core.plans import PLANS, current_entitlement, get_plan

class PlanCatalogueTests(unittest.TestCase):
    def test_plan_keys_are_unique(self):
        keys = [plan.key for plan in PLANS]
        self.assertEqual(len(keys), len(set(keys)))
    def test_community_is_free(self):
        self.assertEqual(get_plan("community").price_inr, 0)
        self.assertEqual(get_plan("community").billing, "Free forever")
    def test_one_time_prices_are_proposals(self):
        self.assertEqual(get_plan("personal").price_inr, 499)
        self.assertEqual(get_plan("professional").price_inr, 999)
        self.assertIn("proposed", get_plan("personal").billing)
    def test_business_is_custom(self):
        self.assertIsNone(get_plan("business").price_inr)
    def test_unknown_plan_is_rejected(self):
        with self.assertRaises(ValueError):
            get_plan("enterprise")
    def test_beta_does_not_enable_paid_activation(self):
        self.assertFalse(current_entitlement()["paid_activation_available"])

if __name__ == "__main__":
    unittest.main()
