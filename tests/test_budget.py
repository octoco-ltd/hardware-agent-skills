import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/power-budget/scripts/budget.py"


def budget(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], text=True, capture_output=True)


class BudgetTest(unittest.TestCase):
    def test_recorder_rail_losses(self):
        result = budget("--hours", "48", "--mah", "400", "--usable", "0.8",
                        "--battery-v", "4", "--rail-state", "2", "3", "30", ".75", ".1",
                        "--rail-state", "8", "3", ".5", ".5", ".1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Mean 6.7 mA", result.stdout)
        self.assertIn("Peak state 30.1 mA", result.stdout)
        self.assertIn("Required usable 321.6 mAh", result.stdout)
        self.assertIn("Required nominal 402 mAh", result.stdout)
        self.assertIn("Charge-only runtime 47.761194 h", result.stdout)
        self.assertIn("Runtime margin -0.23880597 h", result.stdout)

    def test_sensor_usable_capacity(self):
        result = budget("--hours", "96", "--usable-mah", "180",
                        "--state", "59", ".05", "--state", "1", "90")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Required usable 148.72 mAh", result.stdout)
        self.assertNotIn("Required nominal", result.stdout)
        self.assertIn("Charge-only runtime 116.19", result.stdout)
        self.assertIn("Peak state 90 mA (pulse capability unchecked)", result.stdout)

    def test_disjoint_direct_and_converted_intervals(self):
        result = budget("--hours", "1", "--usable-mah", "10", "--battery-v", "5",
                        "--rail-state", "1", "2", "10", ".8", "1", "--state", "2", "0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Mean 2 mA", result.stdout)
        self.assertIn("Charge-only runtime 5 h", result.stdout)

    def test_invalid_inputs(self):
        for args in (
            "--mah 100 --state 1 1",
            "--mah 100 --usable 1.1 --state 1 1",
            "--usable-mah 100 --usable .9 --state 1 1",
            "--usable-mah 100",
            "--usable-mah 100 --state 0 1",
            "--usable-mah 100 --state 1 -1",
            "--usable-mah 100 --state 1 0",
            "--usable-mah 100 --state 1 nan",
            "--usable-mah inf --state 1 1",
            "--usable-mah 100 --rail-state 1 3 1 .9 0",
            "--usable-mah 100 --battery-v 4 --rail-state 1 3 1 1.1 0",
            "--usable-mah 100 --battery-v 4 --rail-state 1 3 1 0 0",
        ):
            with self.subTest(args=args):
                result = budget("--hours", "1", *args.split())
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
