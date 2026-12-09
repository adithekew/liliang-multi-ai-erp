import unittest
from research.inventory_decision import recommendation

class InventoryDecisionTests(unittest.TestCase):
    def test_pack_and_minimum(self):
        r=recommendation(demand_over_protection_period_kg=100,safety_stock_kg=20,
            on_hand_kg=90,confirmed_inbound_kg=10,backorders_kg=5,pack_size_kg=10,minimum_order_kg=30)
        self.assertEqual(r["net_requirement_kg"],25)
        self.assertEqual(r["suggested_order_kg"],30)
        self.assertFalse(r["auto_reorder"])
    def test_no_need(self):
        r=recommendation(demand_over_protection_period_kg=10,safety_stock_kg=0,
            on_hand_kg=20,confirmed_inbound_kg=0,backorders_kg=0,pack_size_kg=5,minimum_order_kg=10)
        self.assertEqual(r["suggested_order_kg"],0)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            recommendation(demand_over_protection_period_kg=10,safety_stock_kg=0,
                on_hand_kg=20,confirmed_inbound_kg=0,backorders_kg=0,pack_size_kg=0)
