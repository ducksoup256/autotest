import unittest

from workshop.inventory import add_stock, create_inventory, get_stock, remove_stock


class StockRemovalTests(unittest.TestCase):
    def assert_rejected_removal(self, inventory, item, quantity, exception):
        before = inventory.copy()
        with self.assertRaises(exception):
            remove_stock(inventory, item, quantity)
        self.assertEqual(inventory, before)

    def test_a02_at_01_existing_item(self):
        inventory = create_inventory()
        self.assertEqual(remove_stock(inventory, "bolt", 5), 7)
        self.assertEqual(inventory["bolt"], 7)

    def test_a02_at_02_complete_depletion(self):
        inventory = create_inventory()
        self.assertEqual(remove_stock(inventory, "bolt", 12), 0)
        self.assertIn("bolt", inventory)
        self.assertEqual(inventory["bolt"], 0)
        self.assertIs(type(inventory["bolt"]), int)

    def test_a02_at_03_repeated_removals(self):
        inventory = create_inventory()
        self.assertEqual(remove_stock(inventory, "bolt", 2), 10)
        self.assertEqual(inventory["bolt"], 10)
        self.assertEqual(remove_stock(inventory, "bolt", 3), 7)
        self.assertEqual(inventory["bolt"], 7)

    def test_a02_at_04_unrelated_entries(self):
        inventory = create_inventory()
        self.assertEqual(remove_stock(inventory, "bolt", 5), 7)
        self.assertEqual(inventory, {"bolt": 7, "nut": 20, "washer": 0})

    def test_a02_at_05_add_then_remove(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "bolt", 5), 17)
        self.assertEqual(inventory["bolt"], 17)
        self.assertEqual(remove_stock(inventory, "bolt", 3), 14)
        self.assertEqual(inventory["bolt"], 14)

    def test_a02_at_06_remove_new_item(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "hammer", 4), 4)
        self.assertEqual(inventory["hammer"], 4)
        self.assertEqual(remove_stock(inventory, "hammer", 2), 2)
        self.assertEqual(inventory["hammer"], 2)

    def test_a02_at_07_query_remaining_stock(self):
        inventory = create_inventory()
        self.assertEqual(remove_stock(inventory, "nut", 1), 19)
        self.assertEqual(inventory["nut"], 19)
        self.assertEqual(get_stock(inventory, "nut"), 19)

    def test_a02_at_08_independent_inventory(self):
        first = create_inventory()
        second = create_inventory()
        before = second.copy()
        self.assertEqual(remove_stock(first, "bolt", 5), 7)
        self.assertEqual(first["bolt"], 7)
        self.assertEqual(second, before)

    def test_a02_at_09_case_sensitive_item(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, "Bolt", 3), 3)
        self.assertEqual(inventory["Bolt"], 3)
        self.assertEqual(remove_stock(inventory, "Bolt", 2), 1)
        self.assertEqual(inventory["Bolt"], 1)
        self.assertEqual(inventory["bolt"], 12)

    def test_a02_at_10_exact_identifier(self):
        inventory = create_inventory()
        self.assertEqual(add_stock(inventory, " bolt ", 3), 3)
        self.assertEqual(inventory[" bolt "], 3)
        self.assertEqual(remove_stock(inventory, " bolt ", 2), 1)
        self.assertEqual(inventory[" bolt "], 1)
        self.assertEqual(inventory["bolt"], 12)

    def test_a02_at_11_insufficient_stock(self):
        self.assert_rejected_removal(create_inventory(), "bolt", 13, ValueError)

    def test_a02_at_12_zero_stock(self):
        self.assert_rejected_removal(create_inventory(), "washer", 1, ValueError)

    def test_a02_at_13_unknown_item(self):
        self.assert_rejected_removal(create_inventory(), "hammer", 1, KeyError)

    def test_a02_at_14_unknown_case_variant(self):
        self.assert_rejected_removal(create_inventory(), "Bolt", 1, KeyError)

    def test_a02_at_15_empty_inventory(self):
        self.assert_rejected_removal({}, "bolt", 1, KeyError)

    def test_a02_at_16_remove_after_depletion(self):
        inventory = create_inventory()
        self.assertEqual(remove_stock(inventory, "bolt", 12), 0)
        self.assertEqual(inventory["bolt"], 0)
        self.assert_rejected_removal(inventory, "bolt", 1, ValueError)
        self.assertIn("bolt", inventory)
        self.assertEqual(inventory["bolt"], 0)

    def test_a02_at_17_zero_quantity(self):
        self.assert_rejected_removal(create_inventory(), "bolt", 0, ValueError)

    def test_a02_at_18_negative_quantity(self):
        self.assert_rejected_removal(create_inventory(), "bolt", -3, ValueError)

    def test_a02_at_19_float_quantity(self):
        self.assert_rejected_removal(create_inventory(), "bolt", 1.5, TypeError)

    def test_a02_at_20_string_quantity(self):
        self.assert_rejected_removal(create_inventory(), "bolt", "5", TypeError)

    def test_a02_at_21_true_quantity(self):
        self.assert_rejected_removal(create_inventory(), "bolt", True, TypeError)

    def test_a02_at_22_false_quantity(self):
        self.assert_rejected_removal(create_inventory(), "bolt", False, TypeError)

    def test_a02_at_23_empty_item(self):
        self.assert_rejected_removal(create_inventory(), "", 3, ValueError)

    def test_a02_at_24_whitespace_item(self):
        self.assert_rejected_removal(create_inventory(), "  ", 3, ValueError)

    def test_a02_at_25_non_string_item(self):
        self.assert_rejected_removal(create_inventory(), 123, 3, TypeError)

    def test_a02_at_26_unknown_item_zero_quantity(self):
        self.assert_rejected_removal(create_inventory(), "hammer", 0, ValueError)

    def test_a02_at_27_unknown_item_boolean_quantity(self):
        self.assert_rejected_removal(create_inventory(), "hammer", True, TypeError)

    def test_a02_at_28_empty_item_boolean_quantity(self):
        self.assert_rejected_removal(create_inventory(), "", True, ValueError)
