import importlib.util
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import TestCase

SKILL = Path(__file__).resolve().parents[1] / "skills/enclosure-design"
SOURCE = SKILL / "scripts/check_harness.py"
EXAMPLE = SKILL / "examples/harness.json"
spec = importlib.util.spec_from_file_location("check_harness", SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def example():
    return json.loads(EXAMPLE.read_text())


class Harness(TestCase):
    def test_independent_lengths(self):
        case = example()
        rows = module.review(case)
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r["passes"] for r in rows if len(set(r["cases"])) == 1))
        failures = [r for r in rows if not r["passes"]]
        self.assertEqual(len(failures), 1)
        hit = failures[0]
        self.assertEqual(hit["cases"], ["long", "short"])
        self.assertEqual(hit["indices"], [4, 4])
        self.assertEqual(hit["distance_mm"], 0)
        (worst,) = module.review(case, worst_only=True)
        self.assertEqual(worst["cases"], hit["cases"])
        self.assertEqual(worst["indices"], hit["indices"])
        self.assertEqual(worst["case_pairs"], 4)
        self.assertLess(worst["margin_mm"], hit["margin_mm"])

    def test_different_counts_reversed_route_and_off_index(self):
        case = example()
        leads = case["leads"]
        leads["third"] = {
            "diameter_mm": 0.75,
            "routes": {"fixed": [[6, 1, 2], [6, 0, 2], [6, -1, 2]]},
        }
        leads["upper"]["routes"]["extra"] = [[8, 0, 4], [6, 0, 2], [0, 0, 4]]
        rows = module.review(case)
        self.assertEqual(len(rows), 2 * 3 + 2 * 1 + 3 * 1)
        self.assertEqual(
            sum(r["case_pairs"] for r in module.review(case, True)), len(rows)
        )
        for row in rows:
            p, q = [leads[k]["routes"][c] for k, c in zip(row["leads"], row["cases"])]
            expected = min(math.dist(x, y) for x, y in itertools.product(p, q))
            self.assertAlmostEqual(row["distance_mm"], expected)
            i, j = row["indices"]
            self.assertAlmostEqual(math.dist(p[i], q[j]), expected)

    def test_bound_preserves_minimum_on_dense_paths(self):
        case = example()
        upper = [[0, i / 8, 0] for i in range(-50, 51)]
        case["leads"]["upper"]["routes"] = {"fixed": upper}
        for centre, z in [(156, 0), (157, 0), (157, 1.75)]:
            lower = [[(i - centre) / 8, 0, z] for i in range(255)]
            case["leads"]["lower"]["routes"] = {"arch": lower}
            expected = min(math.dist(p, q) for p, q in itertools.product(lower, upper))
            (row,) = module.review(case, worst_only=True)
            self.assertEqual(row["distance_mm"], expected)
            self.assertEqual(row["indices"], [centre, 50])

    def test_parallel_jackets_and_sampling(self):
        case = example()
        case["clearance_mm"] = 0.04
        lower, upper = case["leads"].values()
        for count, bound in ((10, -0.05), (50, 0.03), (200, 0.045)):
            for lead, y in ((lower, 0), (upper, 0.85)):
                lead["diameter_mm"] = 0.8
                lead["routes"] = {
                    "fixed": [[i / count, y, 0] for i in range(count + 1)]
                }
            (row,) = module.review(case)
            self.assertAlmostEqual(row["sample_gap_mm"], 0.05)
            self.assertAlmostEqual(row["gap_lower_bound_mm"], bound)
            self.assertAlmostEqual(row["margin_mm"], bound - 0.04)
            self.assertEqual(row["passes"], bound > 0.04)

        upper["motion_mm"] = 0.01
        (row,) = module.review(case, worst_only=True)
        self.assertAlmostEqual(row["sample_gap_mm"], 0.05)
        self.assertAlmostEqual(row["gap_lower_bound_mm"], 0.035)
        self.assertAlmostEqual(row["margin_mm"], -0.005)
        self.assertFalse(row["passes"])

    def test_crossing_between_samples(self):
        case = example()
        case["leads"]["lower"]["routes"] = {"fixed": [[-1, 0, 0], [1, 0, 0]]}
        case["leads"]["upper"]["routes"] = {"fixed": [[0, -2, 0], [0, 2, 0]]}
        (row,) = module.review(case)
        self.assertEqual(row["step_mm"], [2, 4])
        self.assertAlmostEqual(row["margin_mm"], math.sqrt(5) - 3 - 0.5 - 0.2)
        self.assertFalse(row["passes"])

    def test_displacement_and_equality(self):
        case = example()
        case["clearance_mm"] = 0.25
        a, b = case["leads"].values()
        for lead in (a, b):
            del lead["routes"]["long"]
        a.update(step_mm=2, diameter_mm=1, motion_mm=0.5)
        b.update(motion_mm=1)
        (row,) = module.review(case)
        self.assertEqual(row["margin_mm"], 0)
        self.assertFalse(row["passes"])
        b["motion_mm"] = 0.875
        (row,) = module.review(case)
        self.assertEqual(row["margin_mm"], 0.125)
        self.assertTrue(row["passes"])

    def test_reject_invalid(self):
        for key, value in [
            ("routes", {}),
            ("routes", {"": [[0, 0, 0], [1, 1, 1]]}),
            ("routes", {"a": [[0, 0, 0]]}),
            ("routes", {"a": [[0, 0, 0], [0, 0, 0]]}),
            ("routes", {"a": [[0, 0, 0], [1, True, 1]]}),
            ("routes", {"a": [[0, 0, 0], [1, 2, math.inf]]}),
            ("diameter_mm", 0),
            ("motion_mm", -0.1),
            ("step_mm", 0.75),
            ("motion", 1),
        ]:
            case = example()
            case["leads"]["lower"][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                module.review(case)
        case = example()
        del case["leads"]["upper"]
        with self.assertRaises(ValueError):
            module.review(case)

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "paths.json"

            def run(text):
                path.write_text(text)
                return subprocess.run(
                    [sys.executable, str(SOURCE), str(path), "--worst-only"],
                    capture_output=True,
                    text=True,
                )

            result = run(EXAMPLE.read_text())
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse(json.loads(result.stdout)["pairs"][0]["passes"])
            case = example()
            del case["leads"]["lower"]["routes"]["long"]
            text = json.dumps(case)
            self.assertEqual(run(text).returncode, 0)
            self.assertEqual(run('{"units":"mm",' + text[1:]).returncode, 2)
