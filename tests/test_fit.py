"""Synthetic geometry only. No design files, network or KiCad needed."""

import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import manifold3d as md
import trimesh

LOCATION = (
    Path(__file__).resolve().parents[1] / "skills/enclosure-design/scripts/check_fit.py"
)
MODULE = importlib.util.spec_from_file_location("check_fit", LOCATION)
fit = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(fit)


def block(x, y, z, dx=0, dy=0, dz=0):
    return md.Manifold.cube((x, y, z), True).translate([dx, dy, dz])


class Assembly(TestCase):
    def setUp(self):
        self.tray = block(30, 40, 8) - block(24, 36, 10, dz=2)
        self.anchor = {
            "ref": "A1",
            "package": "Module:Example",
            "side": "back",
            "angle": 90,
        }
        self.board = {
            "edge_mm": [[39, 33], [61, 33], [61, 67], [39, 67]],
            "thickness_mm": 1,
            "footprints": {"A1": [50, 41, "back", 90, "Module:Example"]},
        }
        self.spec = {
            "schema": 1,
            "units": "mm",
            "basis": "Synthetic fixture",
            "pcb_origin": [50, 50],
            "pcb_bottom": -3,
            "inside": [0, 0],
            "extra_height": 0.1,
            "edge_budget": 0.5,
            "interfaces": [dict(self.anchor, target=[0, 9], error=0.1, max_offset=0.2)],
            "antenna": dict(
                self.anchor,
                source="Synthetic drawing, figure 2",
                clearance=8,
                uncertainty=0.2,
                zones=[[-2, 1, -2, 2, 4, 0]],
                obstacles={
                    "cell": [-8, -15, -4, 8, 1, -1],
                    "bracket": [-4, -7, -4, 3, 0, 0],
                },
            ),
            "tray_translation": [0, 0, 0],
        }

    def result(self):
        return {c["check"]: c for c in fit.checks(self.board, self.spec, self.tray)}

    def test_registered_fit_and_clearance(self):
        rows = self.result()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r["pass_check"] for r in rows.values()))
        self.assertAlmostEqual(rows["outline"]["mm"], 1)
        self.assertAlmostEqual(rows["antenna:cell"]["mm"], 9)

    def test_exceeds_pocket_despite_fitting_external_dimensions(self):
        self.board["edge_mm"] = [[37, 33], [63, 33], [63, 67], [37, 67]]
        self.assertAlmostEqual(self.result()["outline"]["outside_mm2"], 68)

    def test_corner_shelf_missing_at_midplane(self):
        self.tray += block(4, 5, 0.1, 11, 17, -2.05)
        self.assertFalse(self.result()["outline"]["pass_check"])

    def test_internal_boss(self):
        self.tray += block(1, 1, 3, 7, 0, -3)
        self.assertFalse(self.result()["outline"]["pass_check"])

    def test_fits_nominal_only(self):
        self.spec["edge_budget"] = 1.01
        self.assertFalse(self.result()["outline"]["pass_check"])

    def test_misaligned_port_despite_enough_room(self):
        self.spec["interfaces"][0]["target"] = [0, 8.8]
        self.assertFalse(self.result()["registration:A1"]["pass_check"])

    def test_metal_inside_guard_with_nonzero_distance(self):
        self.spec["antenna"]["obstacles"]["cell"][4] = 2
        self.assertFalse(self.result()["antenna:cell"]["pass_check"])

    def test_metal_above_antenna(self):
        self.spec["antenna"]["obstacles"]["bracket"] = [0, 11, 6, 1, 12, 7]
        self.assertAlmostEqual(self.result()["antenna:bracket"]["mm"], 9)

    def test_missing_and_duplicate_interfaces(self):
        first = self.spec["interfaces"].pop()
        with self.assertRaisesRegex(ValueError, "no interfaces"):
            self.result()
        self.spec["no_interfaces_reason"] = (
            "Panel without externally registered features"
        )
        self.assertNotIn("registration:A1", self.result())
        self.spec["interfaces"] = [first, first.copy()]
        with self.assertRaisesRegex(ValueError, "unique"):
            self.result()
        self.spec["interfaces"][1]["id"] = "secondary"
        self.assertIn("registration:secondary", self.result())

    def test_wrong_rotation_and_side(self):
        for i, v in [(2, "front"), (3, 180), (4, "different")]:
            before = self.board["footprints"]["A1"][i]
            self.board["footprints"]["A1"][i] = v
            with self.assertRaises(ValueError):
                self.result()
            self.board["footprints"]["A1"][i] = before

    def test_missing_evidence(self):
        for item in ("zones", "source", "obstacles"):
            before = self.spec["antenna"][item]
            self.spec["antenna"][item] = None
            with self.assertRaises((ValueError, TypeError)):
                self.result()
            self.spec["antenna"][item] = before
        self.spec["antenna"] = None
        with self.assertRaises(ValueError):
            self.result()
        self.spec["no_radio_reason"] = "No radio fitted on this control"
        self.assertEqual(len(self.result()), 2)

    def test_wrong_units_and_translation(self):
        for field, val in [
            ("units", "inch"),
            ("pcb_bottom", 15),
            ("edge_budget", float("nan")),
            ("pcb_origin", [50, 95]),
            ("extra_height", -0.2),
        ]:
            old = self.spec[field]
            self.spec[field] = val
            with self.assertRaises(ValueError):
                self.result()
            self.spec[field] = old

    def artifacts(self, tmp):
        paths = {n: Path(tmp) / n for n in ["pcb", "export", "tray", "manifest"]}
        paths["pcb"].write_text("synthetic board")
        self.board["pcb_sha256"] = fit.digest(paths["pcb"])
        paths["export"].write_text(json.dumps(self.board))
        mesh = self.tray.to_mesh()
        trimesh.Trimesh(mesh.vert_properties, mesh.tri_verts).export(
            paths["tray"], file_type="stl"
        )
        self.spec["sha256"] = {
            k: fit.digest(paths[k]) for k in ["pcb", "export", "tray"]
        }
        paths["manifest"].write_text(json.dumps(self.spec))
        return paths

    def test_real_stl_roundtrip_and_stale_artifacts(self):
        with TemporaryDirectory() as tmp:
            paths = self.artifacts(tmp)
            self.assertEqual(fit.run(**paths)["status"], "PASS")
            for key in ("pcb", "export", "tray"):
                original = paths[key].read_bytes()
                paths[key].write_bytes(original + b" ")
                with self.assertRaisesRegex(ValueError, "Stale"):
                    fit.run(**paths)
                paths[key].write_bytes(original)

    def package(self, side="back"):
        # A closed case with floor at -3, ceiling at +3 and PCB at -1..0.
        self.tray = block(30, 40, 8) - block(24, 36, 6)
        self.board["footprints"]["S2"] = [53, 46, side, 0, "Sensor:Test"]
        self.spec["pcb_bottom"] = -1
        item = {
            "ref": "S2",
            "side": side,
            "angle": 0,
            "package": "Sensor:Test",
            "xy_box": [-1, -1, 1, 1],
            "mpn": "DEMO-6",
            "drawing": "Synthetic rev A p. 2",
            "height_max": 1.5,
            "mount": 0.1,
            "mount_basis": "Test build A",
            "guard_depth": 1.7,
            "clearance": 0.2,
            "model": {
                "mpn": "DEMO-6",
                "verified": True,
                "source": "Synthetic model A",
                "depth": 1.4,
            },
        }
        self.spec["installed"] = [item]
        return item

    def test_installed_front_and_back(self):
        for side, limits, gap in (
            ("front", [0, 1.8], 1.2),
            ("back", [-2.7, -0.9], 0.3),
        ):
            self.package(side)
            row = self.result()["installed:S2"]
            self.assertTrue(row["pass_check"])
            self.assertAlmostEqual(row["mm"], gap)
            self.assertAlmostEqual(row["guard_margin_mm"], 0.1)
            for a, b in zip(row["tested_z_mm"], limits):
                self.assertAlmostEqual(a, b)

    def test_mount_exceeds_guard_despite_case_gap(self):
        item = self.package()
        item["guard_depth"] = 1.5
        row = self.result()["installed:S2"]
        self.assertAlmostEqual(row["mm"], 0.4)
        self.assertAlmostEqual(row["guard_margin_mm"], -0.1)
        self.assertEqual(row["issues"], ["guard below installed maximum"])
        item.update(guard_depth=1.6, height_max=1.4, mount=0.2)
        self.assertTrue(self.result()["installed:S2"]["pass_check"])

    def test_guard_shorter_than_drawing_and_case_collision(self):
        item = self.package()
        item["height_max"] = 2.1
        row = self.result()["installed:S2"]
        self.assertEqual(row["mm"], 0)
        self.assertEqual(
            row["issues"], ["guard below installed maximum", "tray clearance"]
        )

    def test_placed_model_reaches_front_ledge_after_board_rise(self):
        item = self.package("front")
        # The rib hangs from the ceiling over a corner of the footprint at (3, 4).
        self.tray += block(1, 1, 0.9, 4.4, 5.4, 2.55)
        self.assertTrue(self.result()["installed:S2"]["pass_check"])
        item["model"]["depth"] = 1.85
        row = self.result()["installed:S2"]
        self.assertAlmostEqual(row["mm"], 0.15)
        self.assertEqual(row["issues"], ["model exceeds guard", "tray clearance"])
        self.spec["extra_height"] = 0
        self.assertEqual(
            self.result()["installed:S2"]["issues"], ["model exceeds guard"]
        )

    def test_model_substitution_never_clears_a_guard(self):
        item = self.package()
        model = item["model"]
        for replacement in (
            None,
            dict(model, verified=False),
            dict(model, mpn="DEMO-7"),
            dict(model, source=" "),
        ):
            item["model"] = replacement
            row = self.result()["installed:S2"]
            self.assertTrue(row["hold"])
            self.assertFalse(row["pass_check"])
            self.assertAlmostEqual(row["mm"], 0.3)

    def test_invalid_or_missing_package_evidence(self):
        item = self.package()
        for key, value in [
            ("drawing", ""),
            ("mount_basis", None),
            ("mount", -1),
            ("guard_depth", True),
            ("height_max", float("nan")),
            ("xy_box", [0, 0, 0, 1]),
            ("xy_box", [10, 10, 12, 12]),
            ("side", "front"),
            ("angle", 90),
        ]:
            with self.subTest(key=key), self.assertRaises((TypeError, ValueError)):
                self.spec["installed"] = [dict(item, **{key: value})]
                self.result()
        for parts in ([], [item, item]):
            self.spec["installed"] = parts
            with self.assertRaises(ValueError):
                self.result()
        self.spec["installed"] = [item]
        with self.assertRaisesRegex(ValueError, "Missing installed packages"):
            fit.checks(self.board, self.spec, self.tray, ["S2", "S3"])
        del item["mount"]
        with self.assertRaises(KeyError):
            self.result()

    def test_each_installed_origin_and_antenna_use_original_registration(self):
        item = self.package()
        self.board["footprints"]["S3"] = [55, 40, "back", 0, "Sensor:Test"]
        self.spec["installed"].append(dict(item, ref="S3"))
        self.tray += block(1, 1, 0.5, 5, 10, -2.75)
        self.spec["antenna"]["obstacles"]["clip"] = [-1, 9, -4, 1, 10, -3]
        rows = self.result()
        self.assertTrue(rows["installed:S2"]["pass_check"])
        self.assertEqual(rows["installed:S3"]["mm"], 0)
        self.assertEqual(rows["antenna:clip"]["mm"], 0)

    def test_registered_installed_status(self):
        with TemporaryDirectory() as tmp:
            paths = self.artifacts(tmp)
            self.assertEqual(fit.run(**paths)["installed_refs"], [])
            with self.assertRaises(ValueError):
                fit.run(**paths, installed=["S2"])
            item = self.package()
            paths = self.artifacts(tmp)
            self.assertEqual(fit.run(**paths, installed=["S2"])["status"], "PASS")
            item["guard_depth"] = 1.5
            self.assertEqual(fit.run(**self.artifacts(tmp))["status"], "FAIL")
            item["model"] = None
            report = fit.run(**self.artifacts(tmp))
            self.assertEqual(report["status"], "HOLD")
            row = next(c for c in report["checks"] if c["check"] == "installed:S2")
            self.assertIn("guard below installed maximum", row["issues"])

    def test_rear_overhang_catches_ledge_at_upper_seat(self):
        item = self.package()
        self.board["footprints"]["S2"][0] = 60
        item.update(xy_box=[-1, -1, 1.75, 1], clearance=0.08)
        self.tray += block(0.8, 3, 0.3, 12, 4, -0.76)
        self.assertEqual(self.result()["installed:S2"]["mm"], 0)
        self.spec["extra_height"] = 0
        self.assertAlmostEqual(self.result()["installed:S2"]["mm"], 0.09)
