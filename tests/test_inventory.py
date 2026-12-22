import subprocess
import sys
import unittest

from workshop.inventory import create_inventory, get_stock


class InventoryTests(unittest.TestCase):
    def test_b00_at_01_initial_inventory(self):
        self.assertEqual(create_inventory(), {"bolt": 12, "nut": 20, "washer": 0})

    def test_b00_at_02_quantities(self):
        for quantity in create_inventory().values():
            self.assertIs(type(quantity), int)
            self.assertGreaterEqual(quantity, 0)

    def test_b00_at_03_distinct_dictionaries(self):
        self.assertIsNot(create_inventory(), create_inventory())

    def test_b00_at_04_independent_mutation(self):
        first = create_inventory()
        second = create_inventory()
        first["bolt"] = 99
        self.assertEqual(second, {"bolt": 12, "nut": 20, "washer": 0})

    def test_b00_at_05_bolt(self):
        self.assertEqual(get_stock(create_inventory(), "bolt"), 12)

    def test_b00_at_06_nut(self):
        self.assertEqual(get_stock(create_inventory(), "nut"), 20)

    def test_b00_at_07_washer(self):
        self.assertEqual(get_stock(create_inventory(), "washer"), 0)

    def test_b00_at_08_unknown_item(self):
        self.assertEqual(get_stock(create_inventory(), "hammer"), 0)

    def test_b00_at_09_case_sensitivity(self):
        self.assertEqual(get_stock(create_inventory(), "Bolt"), 0)

    def test_b00_at_10_queries_preserve_inventory(self):
        inventory = create_inventory()
        before = inventory.copy()
        get_stock(inventory, "bolt")
        get_stock(inventory, "hammer")
        self.assertEqual(inventory, before)

    def test_b00_at_11_empty_inventory(self):
        inventory = {}
        self.assertEqual(get_stock(inventory, "bolt"), 0)
        self.assertEqual(inventory, {})

    def test_b00_at_12_package_imports_are_silent(self):
        result = subprocess.run(
            [sys.executable, "-B", "-c", "import workshop.inventory; import tests"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")
