import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

from workshop.cli import main
from workshop.inventory import add_stock, create_inventory, remove_stock
from workshop.reporting import format_inventory


INITIAL_REPORT = "Workshop inventory\nbolt: 12\nnut: 20\nwasher: 0\nTotal units: 32"
HELP_OUTPUT = "Usage: python -m workshop.cli [--help]\n"
ERROR_OUTPUT = "Error: unsupported arguments\n"


class ReportingTests(unittest.TestCase):
    def assert_cli_output(self, argv, status, stdout, stderr):
        captured_stdout = io.StringIO()
        captured_stderr = io.StringIO()
        with redirect_stdout(captured_stdout), redirect_stderr(captured_stderr):
            result = main(argv)
        self.assertEqual(result, status)
        self.assertEqual(captured_stdout.getvalue(), stdout)
        self.assertEqual(captured_stderr.getvalue(), stderr)

    def test_a03_at_01_initial_inventory(self):
        self.assertEqual(format_inventory(create_inventory()), INITIAL_REPORT)

    def test_a03_at_02_insertion_order(self):
        inventory = {"washer": 0, "nut": 20, "bolt": 12}
        self.assertEqual(format_inventory(inventory), INITIAL_REPORT)

    def test_a03_at_03_empty_inventory(self):
        self.assertEqual(format_inventory({}), "Workshop inventory\nTotal units: 0")

    def test_a03_at_04_zero_stock(self):
        self.assertEqual(
            format_inventory({"washer": 0}),
            "Workshop inventory\nwasher: 0\nTotal units: 0",
        )

    def test_a03_at_05_case_sensitive_order(self):
        self.assertEqual(
            format_inventory({"bolt": 12, "Bolt": 2}),
            "Workshop inventory\nBolt: 2\nbolt: 12\nTotal units: 14",
        )

    def test_a03_at_06_identifier_whitespace(self):
        self.assertEqual(
            format_inventory({" bolt ": 2, "bolt": 12}),
            "Workshop inventory\n bolt : 2\nbolt: 12\nTotal units: 14",
        )

    def test_a03_at_07_large_quantities(self):
        self.assertEqual(
            format_inventory({"nut": 1000, "bolt": 25}),
            "Workshop inventory\nbolt: 25\nnut: 1000\nTotal units: 1025",
        )

    def test_a03_at_08_read_only_formatting(self):
        inventory = create_inventory()
        before = inventory.copy()
        format_inventory(inventory)
        self.assertEqual(inventory, before)

    def test_a03_at_09_deterministic_formatting(self):
        inventory = create_inventory()
        self.assertEqual(format_inventory(inventory), format_inventory(inventory))

    def test_a03_at_10_silent_formatting(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = format_inventory(create_inventory())
        self.assertIsInstance(result, str)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")

    def test_a03_at_11_add_existing_stock(self):
        inventory = create_inventory()
        add_stock(inventory, "bolt", 5)
        self.assertEqual(
            format_inventory(inventory),
            "Workshop inventory\nbolt: 17\nnut: 20\nwasher: 0\nTotal units: 37",
        )

    def test_a03_at_12_add_new_item(self):
        inventory = create_inventory()
        add_stock(inventory, "hammer", 3)
        self.assertEqual(
            format_inventory(inventory),
            "Workshop inventory\nbolt: 12\nhammer: 3\nnut: 20\nwasher: 0\nTotal units: 35",
        )

    def test_a03_at_13_remove_stock(self):
        inventory = create_inventory()
        remove_stock(inventory, "bolt", 5)
        self.assertEqual(
            format_inventory(inventory),
            "Workshop inventory\nbolt: 7\nnut: 20\nwasher: 0\nTotal units: 27",
        )

    def test_a03_at_14_complete_depletion(self):
        inventory = create_inventory()
        remove_stock(inventory, "bolt", 12)
        self.assertEqual(
            format_inventory(inventory),
            "Workshop inventory\nbolt: 0\nnut: 20\nwasher: 0\nTotal units: 20",
        )

    def test_a03_at_15_combined_stock_changes(self):
        inventory = create_inventory()
        add_stock(inventory, "bolt", 5)
        remove_stock(inventory, "nut", 3)
        add_stock(inventory, "hammer", 4)
        self.assertEqual(
            format_inventory(inventory),
            "Workshop inventory\nbolt: 17\nhammer: 4\nnut: 17\nwasher: 0\nTotal units: 38",
        )

    def test_a03_at_16_rejected_removal(self):
        inventory = create_inventory()
        self.assertEqual(format_inventory(inventory), INITIAL_REPORT)
        with self.assertRaises(ValueError):
            remove_stock(inventory, "bolt", 13)
        self.assertEqual(format_inventory(inventory), INITIAL_REPORT)

    def test_a03_at_17_main_report(self):
        self.assert_cli_output([], 0, INITIAL_REPORT + "\n", "")

    def test_a03_at_18_main_long_help(self):
        self.assert_cli_output(["--help"], 0, HELP_OUTPUT, "")

    def test_a03_at_19_main_short_help(self):
        self.assert_cli_output(["-h"], 0, HELP_OUTPUT, "")

    def test_a03_at_20_main_invalid_argument(self):
        self.assert_cli_output(["unknown"], 2, "", ERROR_OUTPUT)

    def test_a03_at_21_main_invalid_combination(self):
        argv = ["--help", "unknown"]
        before = argv.copy()
        self.assert_cli_output(argv, 2, "", ERROR_OUTPUT)
        self.assertEqual(argv, before)

    def test_a03_at_22_cli_module_report(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "workshop.cli"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, INITIAL_REPORT + "\n")
        self.assertEqual(result.stderr, "")

    def test_a03_at_23_cli_module_invalid_argument(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "workshop.cli", "unknown"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, ERROR_OUTPUT)

    def test_a03_at_24_silent_module_imports(self):
        result = subprocess.run(
            [sys.executable, "-B", "-c", "import workshop.reporting; import workshop.cli"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")
