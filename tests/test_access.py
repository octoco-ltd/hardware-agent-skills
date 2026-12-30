"""Access tests use synthetic geometry in mm."""

import importlib.util
import math
import unittest
from pathlib import Path

file = (
    Path(__file__).resolve().parents[1]
    / "skills/enclosure-design/scripts/check_access.py"
)
spec = importlib.util.spec_from_file_location("access", file)
access = importlib.util.module_from_spec(spec)
spec.loader.exec_module(access)


class TestAccess(unittest.TestCase):
    parts = [
        ("P1", "front", (0, 0, 1, 1)),
        ("D1", "front", (1.12, 0, 3, 1)),
        ("J2", "back", (0, 0, 5, 5)),
    ]

    def test_boundary_and_reverse_side(self):
        report = access.review(self.parts, ["P1"], 0.12)
        self.assertEqual(report["review"], [])
        self.assertEqual(report["nearest"]["P1"]["neighbour"], "D1")
        self.assertEqual(report["nearest"]["P1"]["gap_mm"], 0.12)

    def test_corners(self):
        parts = self.parts + [("R4", "front", (1.06, 1.08, 1.2, 1.25))]
        report = access.review(parts, ["P1"], 0.12)
        self.assertEqual(len(report["review"]), 1)
        self.assertEqual(report["review"][0]["gap_mm"], 0.10)
        self.assertFalse(report["review"][0]["touch_or_overlap"])

    def test_touch_and_overlap_block_even_with_zero_gap_requested(self):
        for x in (1, 0.95, 0.3):
            parts = self.parts + [("C5", "front", (x, 0.8, 2, 2))]
            self.assertTrue(
                access.review(parts, ["P1"], 0)["review"][0]["touch_or_overlap"]
            )

    def test_bad_data(self):
        for parts, ref, gap in [
            (self.parts, "missing", 0.01),
            (self.parts, "J2", 0.1),
            (self.parts, "P1", -1),
            (self.parts, "P1", math.nan),
            (self.parts + self.parts, "P1", 0),
            (self.parts + [("R2", "front", (0, 0, 0, 1))], "P1", 0),
        ]:
            with self.assertRaises(ValueError):
                access.review(parts, [ref], gap)
