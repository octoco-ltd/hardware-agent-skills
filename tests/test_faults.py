import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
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

    def test_a_fault_may_be_nothing_but_another_test(self):
        result = self.run_plan({"name": "run without its settings", "test": "exit 1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("noticed  run without its settings", result.stdout)

    def test_a_fault_may_bring_its_own_build_and_test(self):
        own = {"build": "cp product.py copy.py", "test": f"{TEST} && grep -q 10 copy.py"}
        result = self.run_plan({**NO_LIMIT, **own}, NO_LIMIT | {"name": "again"}, build="true")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 of 2 faults noticed", result.stdout)

    def test_says_how_a_fault_was_noticed(self):
        self.assertIn("(exit code 1: AssertionError)", self.run_plan(NO_LIMIT).stdout)

    def test_ended_from_outside_it_cleans_up(self):
        (self.root / "check.py").write_text("import time\ntime.sleep(60)\n")
        path = self.root / "faults.json"
        path.write_text(json.dumps({"test": TEST, "timeout_s": 60, "faults": [NO_LIMIT]}))
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        copies = Path(folder.name)
        process = subprocess.Popen([sys.executable, str(SCRIPT), str(path)],
                                   env={**os.environ, "TMPDIR": str(copies)})
        try:
            for _ in range(100):
                if any(copies.glob("faults-*/project/check.py")):
                    break
                time.sleep(0.1)
            process.terminate()
            self.assertEqual(process.wait(10), 143)
        finally:
            process.kill()
        self.assertEqual(list(copies.glob("faults-*")), [])

    def test_project_stays_as_it_was(self):
        self.run_plan(NO_LIMIT)
        self.assertEqual((self.root / "product.py").read_text(), PRODUCT)

    def test_hanging_test_is_stopped_and_counts_as_noticed(self):
        hang = {**NO_LIMIT, "replace": "exec('while True: pass')"}
        result = self.run_plan(hang, timeout_s=2)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("noticed  no limit (ran out of time", result.stdout)
        self.assertIn("1 of them only because the time ran out", result.stdout)

    def test_no_verdict_from_an_unusable_plan(self):
        broken_build = {"name": "x", "build": "exit 3"}
        for faults, plan, message in (
            ([NO_LIMIT], {"test": "exit 1"}, "don't pass without a fault"),
            ([{**NO_LIMIT, "test": "exit 1"}], {}, "don't pass without a fault: exit 1"),
            ([{**NO_LIMIT, "build": "rm check.py"}], {}, "don't pass without a fault"),
            ([{**NO_LIMIT, "test": [TEST]}], {}, "has to be text"),
            ([{**NO_LIMIT, "find": "absent"}], {}, "occurs 0 times"),
            ([{**NO_LIMIT, "find": "value"}], {}, "occurs 2 times"),
            ([{**NO_LIMIT, "file": "../product.py"}], {}, "no file"),
            ([broken_build], {}, "doesn't build"),
            ([{"name": "x", "test": "exit 125"}], {}, "could not run, exit code 125"),
            ([{"name": "x", "test": "no-such-command"}], {}, "could not run, exit code 127"),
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
