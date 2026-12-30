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

    def test_real_stl_roundtrip_and_stale_artifacts(self):
        with TemporaryDirectory() as tmp:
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
            self.assertEqual(fit.run(**paths)["status"], "PASS")
            for key in ("pcb", "export", "tray"):
                original = paths[key].read_bytes()
                paths[key].write_bytes(original + b" ")
                with self.assertRaisesRegex(ValueError, "Stale"):
                    fit.run(**paths)
                paths[key].write_bytes(original)
