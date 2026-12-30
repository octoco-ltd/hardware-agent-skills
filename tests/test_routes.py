"""The filtered search can exit zero without touching a required net."""

from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "check_routes", Path(__file__).resolve().parents[1] / "skills/pcb-routing/scripts/check_routes.py"
)
routes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(routes)


class Boundaries(unittest.TestCase):
    def setUp(self):
        pins = [["U1", "5"], ["C7", "1"]]
        self.plan = {"RAIL": dict(pins=pins, track_layers=["F.Cu"], min_width_mm=0.2, max_vias=0)}
        self.row = dict(pins=pins[::-1], tracks=[("F.Cu", 0.2, 1.1)], vias=0)
        self.report = dict(included_severities=["error", "warning", "exclusion"],
                           source="board.kicad_pcb", kicad_version="10.0.9",
                           ignored_checks=[], schematic_parity=[], unconnected_items=[], violations=[])

    def issues(self, **changes):
        return routes.inspect(self.plan, {"RAIL": self.row | changes})["RAIL"]["review"]

    def test_pins_and_layers(self):
        self.assertFalse(self.issues())
        self.assertEqual(self.issues(pins=self.row["pins"][:1]), ["pin inventory differs"])
        self.assertTrue(self.issues(pins=[["C7", "2"], ["U1", "5"]]))
        self.assertEqual(self.issues(tracks=[("B.Cu", .2, 1)]), ["unexpected track layer"])

    def test_empty_partial_and_zero(self):
        self.assertTrue(self.issues(tracks=[]))
        self.assertTrue(self.issues(tracks=[("F.Cu", .2, 0)]))
        self.assertFalse(self.issues(tracks=[("F.Cu", .2, .01)]))
        self.report["unconnected_items"] = [{}]
        self.assertEqual(routes.native_report(self.report, "board.kicad_pcb")["unconnected_items"], 1)

    def test_unsafe_limits(self):
        self.assertEqual(self.issues(vias=1, tracks=[("F.Cu", .199999, 1)]),
                         ["narrow track", "via limit"])
        for key, bad in (("min_width_mm", float("nan")), ("max_vias", True), ("max_vias", -1),
                         ("track_layers", []), ("pins", [["U1", "1"], ["U1", "1"]])):
            invalid = deepcopy(self.plan)
            invalid["RAIL"][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                routes.validate(invalid)

    def test_empty_or_duplicate_scope(self):
        with self.assertRaises(ValueError):
            routes.validate({})
        with self.assertRaises(ValueError):
            routes.validate(self.plan | {"SECOND": self.plan["RAIL"]})
        with self.assertRaises(ValueError):
            json.loads('{"a":1,"a":2}', object_pairs_hook=routes.unique)

    def test_native_report_coverage(self):
        self.assertFalse(any(routes.native_report(self.report, "board.kicad_pcb").values()))
        for field in ("violations", "ignored_checks", "schematic_parity"):
            self.assertTrue(any(routes.native_report(self.report | {field: [{}]},
                                                     "board.kicad_pcb").values()))
        with self.assertRaises(ValueError):
            routes.native_report(self.report, "another.kicad_pcb")
        with self.assertRaises(ValueError):
            routes.native_report(self.report | {"included_severities": ["error"]}, "board.kicad_pcb")

    def run_native(self, summary, stderr=b""):
        def simulate(cmd, **kwargs):
            self.assertEqual(kwargs["env"]["LC_ALL"], "C")
            self.assertTrue(kwargs["check"])
            self.assertIn("--schematic-parity", cmd)
            path = Path(cmd[cmd.index("-o") + 1])
            path.write_text(json.dumps(self.report))
            return subprocess.CompletedProcess(cmd, 0, summary, stderr)

        with patch.object(routes.subprocess, "run", side_effect=simulate):
            return routes.drc(Path("board.kicad_pcb"))

    def test_parity_requires_positive_completion(self):
        base = b"Found 0 violations\nFound 0 unconnected items\n"
        parity = b"Found 0 schematic parity issues\n"
        saved = b"Saved DRC Report to native.json\n"
        ok = base + parity + saved
        self.assertFalse(any(self.run_native(ok).values()))
        # KiCad can report success and zero mismatches after skipping parity.
        error = b"Failed to fetch schematic netlist for parity tests.\n"
        for summary, diagnostic in (
            (base + saved, error), (base + saved, b""), (ok, error), (b"", b""),
            (base + parity + parity + saved, b""), (ok.replace(b"0 schematic", b"1 schematic"), b""),
        ):
            with self.subTest(summary=summary, diagnostic=diagnostic), self.assertRaises(ValueError):
                self.run_native(summary, diagnostic)
        self.report["schematic_parity"] = [{}]
        mismatch = ok.replace(b"0 schematic", b"1 schematic").replace(b"\n", b"\r\n")
        self.assertEqual(self.run_native(mismatch)["schematic_parity"], 1)
