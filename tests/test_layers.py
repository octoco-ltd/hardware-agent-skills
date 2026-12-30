import importlib.util
from pathlib import Path
from unittest import TestCase

SOURCE = (
    Path(__file__).resolve().parents[1]
    / "skills/schematic-bom-review/scripts/compare_layers.py"
)
spec = importlib.util.spec_from_file_location("compare_layers", SOURCE)
layers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(layers)


def attempt(n, how, ok=False):
    data = {
        "layers": n,
        "change": how,
        "evidence": f"run-{how}-{n}.log",
        "verdict": "violations",
        "opens": 2,
    }
    if ok:
        data.update({m: 0 for m in layers.METRICS})
        data.update({k: "pass" for k in layers.REVIEW})
        data["verdict"] = "routed"
    return data


class Selection(TestCase):
    def check(self, *rows):
        return layers.compare(
            {
                "basis": "Synthetic fixed-outline control board",
                "part_evidence": "Manufacturer drawing A",
                "trials": rows,
            }
        )

    def test_first_success_at_six_is_inconclusive(self):
        result = self.check(attempt(6, "default", True))
        self.assertEqual(result["need_more_attempts"], [2, 4])
        self.assertEqual(result["status"], "HOLD")

    def test_two_wins_when_both_meet_requirements(self):
        result = self.check(attempt(4, "default", True), attempt(2, "rotated", True))
        self.assertEqual(result["lowest_reviewed_layers"], 2)
        self.assertEqual(result["status"], "REVIEW")

    def test_four_with_comparable_trials(self):
        result = self.check(
            attempt(2, "rotated"), attempt(2, "swap"), attempt(4, "planes", True)
        )
        self.assertEqual(result["lowest_reviewed_layers"], 4)
        self.assertEqual(result["status"], "REVIEW")

    def test_bad_or_repeated_metric(self):
        for value in (None, 1, True, -1):
            with self.assertRaises(ValueError):
                self.check({**attempt(2, "test", True), "shorts": value})
        with self.assertRaises(ValueError):
            self.check(attempt(2, "test"), attempt(2, "test"))

    def test_unproven_return_paths_block_a_decision(self):
        partial = {**attempt(2, "rotate", True), "returns": "unknown"}
        result = self.check(partial, attempt(2, "move"), attempt(4, "planes", True))
        self.assertEqual(result["open_at_or_below_candidate"], [2])
        self.assertEqual(result["status"], "HOLD")

    def test_timeout_is_inconclusive(self):
        partial = {
            "layers": 2,
            "verdict": "open",
            "evidence": "run.log",
            "change": "longer run",
        }
        self.assertEqual(
            self.check(partial, attempt(2, "move"), attempt(4, "clean", True))[
                "status"
            ],
            "HOLD",
        )
