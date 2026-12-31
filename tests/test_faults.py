import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/firmware-simulation/scripts/faults.py"
PRODUCT = "def limit(value):\n    return min(value, 10)\n"
WEAK = "from product import limit\nassert limit(5) == 5\n"
STRONG = WEAK + "assert limit(50) == 10\n"
TEST = f"{sys.executable} -B check.py"
NO_LIMIT = {"name": "no limit", "file": "product.py", "find": "min(value, 10)", "replace": "value"}


class FaultsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "product.py").write_text(PRODUCT)
        (self.root / "check.py").write_text(STRONG)

    def run_plan(self, *faults, **plan):
        path = self.root / "faults.json"
        path.write_text(json.dumps({"test": TEST, "timeout_s": 10, "faults": faults, **plan}))
        return subprocess.run([sys.executable, str(SCRIPT), str(path)], text=True,
                              capture_output=True)

    def test_noticed_fault(self):
        result = self.run_plan(NO_LIMIT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("noticed  no limit", result.stdout)

    def test_missed_fault_is_a_hole(self):
        (self.root / "check.py").write_text(WEAK)
        result = self.run_plan(NO_LIMIT)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("MISSED   no limit", result.stdout)
        self.assertIn("0 of 1 faults noticed", result.stdout)

    def test_project_stays_as_it_was(self):
        self.run_plan(NO_LIMIT)
        self.assertEqual((self.root / "product.py").read_text(), PRODUCT)

    def test_hanging_test_is_stopped_and_counts_as_noticed(self):
        hang = {**NO_LIMIT, "replace": "exec('while True: pass')"}
        result = self.run_plan(hang, timeout_s=2)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("(ran out of time)", result.stdout)

    def test_no_verdict_from_an_unusable_plan(self):
        broken_build = {"name": "x", "build": "exit 3"}
        for faults, plan, message in (
            ([NO_LIMIT], {"test": "exit 1"}, "don't pass without a fault"),
            ([{**NO_LIMIT, "find": "absent"}], {}, "occurs 0 times"),
            ([{**NO_LIMIT, "find": "value"}], {}, "occurs 2 times"),
            ([{**NO_LIMIT, "file": "../product.py"}], {}, "no file"),
            ([broken_build], {}, "doesn't build"),
            ([{"name": "nothing"}], {}, "changes nothing"),
            ([NO_LIMIT, NO_LIMIT], {}, "name of its own"),
            ([{**NO_LIMIT, "typo": 1}], {}, "unknown typo"),
            ([], {}, "at least one"),
        ):
            with self.subTest(message=message):
                result = self.run_plan(*faults, **plan)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
