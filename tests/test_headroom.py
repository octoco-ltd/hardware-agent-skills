import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/power-budget"
SCRIPT = SKILL / "scripts/headroom.py"
EXAMPLE = (SKILL / "examples/remote-sensor.json").read_text(encoding="utf-8")


def run_screen(data):
    with tempfile.TemporaryDirectory() as root:
        source = Path(root) / "case.json"
        text = data if isinstance(data, str) else json.dumps(data)
        source.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), str(source)],
                              text=True, capture_output=True)


class SupplyPathTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE)
        self.inlet, self.sensor = self.data["path"]

    def test_healthy_inlet_hides_low_terminal(self):
        result = run_screen(EXAMPLE)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("PASS inlet 11.36..12.59 V, 50..100 mA", result.stdout)
        self.assertIn("FAIL sensor 11.02..12.46 V, 40..80 mA", result.stdout)
        self.assertIn("low -0.08 V", result.stdout)

    def test_exact_boundary_and_decimal_neighbors(self):
        for nominal, code, tag in (("11.479999999999999999", 1, "FAIL"),
                                   ("11.48", 1, "WARN"),
                                   ("11.480000000000000001", 0, "PASS")):
            with self.subTest(nominal=nominal):
                result = run_screen(EXAMPLE.replace("11.4,", nominal + ","))
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertIn(f"{tag} sensor", result.stdout)

    def test_unloaded_high_corner_has_no_assumed_drop(self):
        for node in self.data["path"]:
            node["local_mA"][0] = 0
            node["drop_V"][0] = 0
        self.data["source_V"][0] = 11.5
        self.sensor["operating_V"][1] = 12.5
        result = run_screen(self.data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL sensor", result.stdout)
        self.assertIn("high -0.10 V", result.stdout)

    def test_upstream_current_counts_each_local_load_once(self):
        self.data["source_V"][0] = 11.5
        for limit, tag in ((99, "FAIL"), (100, "WARN"), (101, "PASS")):
            with self.subTest(limit=limit):
                self.inlet["limit_mA"] = limit
                result = run_screen(self.data)
                self.assertEqual(result.returncode, int(tag != "PASS"))
                self.assertIn(f"{tag} inlet", result.stdout)
                self.assertIn("PASS sensor", result.stdout)

    def test_reject_unknown_missing_duplicate_or_invalid_data(self):
        for text in ("{}", '{"source_V":[1,2],"path":[]}', EXAMPLE.replace("loop_ohm", "loop_mohm"),
                     EXAMPLE.replace('"inlet"', '"sensor"'), EXAMPLE.replace('"sensor"', '""'),
                     EXAMPLE.replace('"path":', '"path":[],"path":'),
                     EXAMPLE.replace('"drop_V": [0, 0],', ""),
                     EXAMPLE.replace("11.4, 12.6", "1e9999999, 1e9999999"),
                     EXAMPLE.replace("0.2, 0.4", "0.4, 0.2"),
                     EXAMPLE.replace("120,", "true,"), EXAMPLE.replace("120,", "0,"),
                     EXAMPLE.replace("40, 80", "-1, 80"), EXAMPLE.replace("40, 80", "NaN, 80"),
                     EXAMPLE.replace("40, 80", "40, Infinity"),
                     EXAMPLE.replace("11.4,", "11.4799999999999999999999999999999,")):
            with self.subTest(text=text):
                result = run_screen(text)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(result.stdout)
