"""Synthetic routes. Dimensions are deliberately illustrative and independent of any stack."""

import importlib.util
import math
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_pair",
    Path(__file__).resolve().parents[1] / "skills/pcb-routing/scripts/check_pair.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def line(x, u, y=0, layer="F.Cu", width=0.16):
    return (layer, x, y, u, y, width)


def pair(a, b, limit=0.8, via=0):
    return module.compare(
        {"positive": a, "negative": b},
        {"positive": via, "negative": 0},
        0.16,
        0.14,
        0.14,
        4,
        limit,
    )


class TestPairs(unittest.TestCase):
    def test_equal_length_does_not_prove_pairing(self):
        report = pair([line(0, 42)], [line(0, 22, 0.30), line(22, 41.4, 0.3, "B.Cu")])
        self.assertEqual(report["planar_delta_mm"], 0.6)
        self.assertEqual(report["nets"]["positive"]["outside_mm"], 20)
        self.assertEqual(report["nets"]["negative"]["outside_mm"], 19.4)
        self.assertEqual(len(report["review"]), 2)

    def test_duplicate_projection_and_reversal(self):
        report = pair([line(0, 20)], [line(20, 2, 0.3), line(1, 4, 0.3)])
        self.assertEqual(report["nets"]["positive"]["parallel_mm"], 19)
        self.assertIn("Planar length difference above limit", report["review"])

    def test_diagonal_and_layer(self):
        d = 0.30 * math.sqrt(2)
        a = ("F.Cu", 0, 0, 5, 5, 0.16)
        b = ("F.Cu", -d / 2, d / 2, 5 - d / 2, 5 + d / 2, 0.16)
        self.assertEqual(pair([a], [b])["review"], [])
        for c in [
            ("B.Cu", *b[1:]),
            ("F.Cu", 0, 5, 5, 0, 0.16),
            ("F.Cu", 0, 1, 5, 6, 0.16),
        ]:
            self.assertEqual(pair([a], [c])["nets"]["negative"]["parallel_mm"], 0)

    def test_width_transition_and_missing_limit(self):
        for b, lim, v in [
            (line(0, 10, 0.3, width=0.17), 1, 0),
            (line(0, 10, 0.3), None, 0),
            (line(0, 10, 0.3), 0, 1),
        ]:
            self.assertTrue(pair([line(0, 10)], [b], lim, v)["review"])

    def test_integer_coordinate_projection_near_boundary(self):
        a = ("F.Cu", 0, 0, 5, 5, 0.16)
        d = 0.212132
        b = ("F.Cu", -d, d, 5 - d, 5 + d, 0.16)
        self.assertEqual(pair([a], [b])["nets"]["positive"]["parallel_mm"], 0)
        result = module.compare(
            {"P": [a], "N": [b]}, {"P": 0, "N": 0}, 0.16, 0.13, 0.15, 0, 0
        )
        self.assertEqual(result["review"], [])
        self.assertAlmostEqual(result["nets"]["P"]["parallel_mm"], 7.071068)

    def test_empty_and_invalid(self):
        for a in [[], [line(0, math.nan)], [line(0, 0)], [line(0, 1, width=-1)]]:
            with self.assertRaises(ValueError):
                pair(a, [line(0, 80)])
        for lim in (math.inf, -0.5):
            with self.assertRaises(ValueError):
                pair([line(0, 8)], [line(0, 8, 0.3)], lim)
