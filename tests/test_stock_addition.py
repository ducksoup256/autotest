import unittest

from workshop.inventory import add_stock, create_inventory, get_stock


class StockAdditionTests(unittest.TestCase):
    def assert_rejected_addition(self, item, quantity, exception):
        inventory = create_inventory()
        before = inventory.copy()
        with self.assertRaises(exception):
            add_stock(inventory, item, quantity)
        self.assertEqual(inventory, before)

    def test_a01_at_01_existing_item(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "bolt", 5), 17)
        self.assertEqual(inventory["bolt"], 17)

    def test_a01_at_02_zero_stock(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "washer", 4), 4)
        self.assertEqual(inventory["washer"], 4)

    def test_a01_at_03_new_item(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "hammer", 3), 3)
        self.assertEqual(inventory["hammer"], 3)

    def test_a01_at_04_repeated_additions(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "bolt", 2), 14)
        self.assertEqual(inventory["bolt"], 14)
        self.assertEqual(add_stock(inventory, "bolt", 3), 17)
        self.assertEqual(inventory["bolt"], 17)

    def test_a01_at_05_case_sensitive_item(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "Bolt", 2), 2)
        self.assertEqual(inventory["Bolt"], 2)
        self.assertEqual(inventory["bolt"], 12)

    def test_a01_at_06_unrelated_entries(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "bolt", 5), 17)
        self.assertEqual(inventory, {"bolt": 17, "nut": 20, "washer": 0})

    def test_a01_at_07_empty_inventory(self):
        inventory = {}
        self.assertEqual(add_stock(inventory, "hammer", 3), 3)
        self.assertEqual(inventory, {"hammer": 3})

    def test_a01_at_08_query_added_stock(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "nut", 1), 21)
        self.assertEqual(inventory["nut"], 21)
        self.assertEqual(get_stock(inventory, "nut"), 21)

    def test_a01_at_09_independent_inventory(self):
        first = create_inventory()
        second = create_inventory()
        before = second.copy()
        self.assertEqual(add_stock(first, "bolt", 5), 17)
        self.assertEqual(first["bolt"], 17)
        self.assertEqual(second, before)

    def test_a01_at_10_zero_quantity(self):
        self.assert_rejected_addition("bolt", 0, ValueError)

    def test_a01_at_11_negative_quantity(self):
        self.assert_rejected_addition("bolt", -3, ValueError)

    def test_a01_at_12_float_quantity(self):
        self.assert_rejected_addition("bolt", 1.5, TypeError)

    def test_a01_at_13_string_quantity(self):
        self.assert_rejected_addition("bolt", "5", TypeError)

    def test_a01_at_14_true_quantity(self):
        self.assert_rejected_addition("bolt", True, TypeError)

    def test_a01_at_15_false_quantity(self):
        self.assert_rejected_addition("bolt", False, TypeError)

    def test_a01_at_16_empty_item(self):
        self.assert_rejected_addition("", 3, ValueError)

    def test_a01_at_17_whitespace_item(self):
        self.assert_rejected_addition("  ", 3, ValueError)

    def test_a01_at_18_non_string_item(self):
        self.assert_rejected_addition(123, 3, TypeError)

    def test_a01_at_19_zero_for_unknown_item(self):
        self.assert_rejected_addition("hammer", 0, ValueError)

    def test_a01_at_20_exact_item_identifier(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, " bolt ", 2), 2)
        self.assertEqual(inventory[" bolt "], 2)
        self.assertEqual(inventory["bolt"], 12)
