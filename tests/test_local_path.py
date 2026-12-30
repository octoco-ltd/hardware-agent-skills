"""Regression shapes for local feed and return routing. All lengths in mm."""

import importlib.util
import math
import unittest
from pathlib import Path

import shapely as sh

spec = importlib.util.spec_from_file_location(
    "local_path",
    Path(__file__).resolve().parents[1] / "skills/pcb-routing/scripts/local_path.py",
)
path = importlib.util.module_from_spec(spec)
spec.loader.exec_module(path)


def search(solid, limit=1.5, step=0.025):
    return path.screen(solid, (0, 0), (1, 0), limit, step)


class ShortRoute(unittest.TestCase):
    def test_axis_and_oblique_off_grid(self):
        plane = sh.box(-1, -1, 2, 2)
        self.assertAlmostEqual(search(plane, 1), 1)
        self.assertIsNone(search(plane, 0.99))
        length = path.screen(plane, (0, 0), (0.712, 0.712), 1.1, 0.025)
        self.assertAlmostEqual(length, 0.712 * math.sqrt(2))

    def test_close_pads_long_way_round(self):
        gap = sh.box(0.25, -1, 0.75, 0.8)
        u = sh.box(-0.2, -0.2, 1.2, 1).difference(gap)
        self.assertIsNone(search(u))
        self.assertGreater(search(u, 3), 2)

    def test_hidden_slot_and_single_point(self):
        self.assertIsNone(
            search(sh.union_all([sh.box(-1, -1, 0.502, 1), sh.box(0.503, -1, 2, 1)]))
        )
        self.assertIsNone(
            search(sh.union_all([sh.box(-1, -1, 0.5, 0), sh.box(0.5, 0, 2, 1)]))
        )

    def test_drill_severs_track(self):
        data = {"lines": [((0, 0), (1, 0), 0.2)], "holes": [], "contours": []}
        self.assertAlmostEqual(search(path.copper(data)), 1)
        data["holes"] = [((0.5, 0), 0.24)]
        self.assertIsNone(search(path.copper(data)))

    def test_fractured_ground_fill(self):
        points = [
            (-1, -1),
            (2, -1),
            (2, 1),
            (-1, 1),
            (-1, -1),
            (0.1, -0.9),
            (0.1, 0.9),
            (0.9, 0.9),
            (0.9, -0.9),
            (0.1, -0.9),
            (-1, -1),
        ]
        shape = path.copper({"lines": [], "holes": [], "contours": [points]})
        self.assertFalse(shape.contains(sh.Point(0.5, 0)))
        self.assertIsNone(search(shape))

    def test_grid_resolution_matters(self):
        strip = sh.box(-0.1, -0.024, 1.1, 0.024)
        self.assertIsNone(search(strip))
        self.assertAlmostEqual(search(strip, step=0.01), 1)

    def test_unsafe_budget(self):
        for value in (-1, 0, math.nan, math.inf):
            with self.assertRaises(ValueError):
                search(None, limit=value)
            with self.assertRaises(ValueError):
                search(None, step=value)
        with self.assertRaises(ValueError):
            search(None, step=0.0001)
