"""Synthetic two-board link geometry. The native round trip requires KiCad 10."""

import importlib.util
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).parents[1] / "skills/enclosure-design/scripts/check_links.py"
MODULE = importlib.util.spec_from_file_location("check_links", SCRIPT)
links = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(links)


def example():
    side = dict(
        rotation=0,
        mirror_x=False,
        offset=[0, 0],
        bore_minus=0.1,
        position_error=0.03,
        extra_thickness=0.1,
    )
    return dict(
        units="mm",
        source="Synthetic limits for exercise",
        upper=dict(side, origin=[10, 20]),
        lower=dict(
            side,
            origin=[40, 50],
            offset=[1, 1],
            mirror_x=True,
            rotation=90,
            position_error=0.04,
        ),
        gap_min=7.1,
        assembly_error=0.1,
        wire_max=0.6,
        radial_reserve=0.04,
        max_tilt_deg=0,
        links=[
            dict(upper=["P1", "1", "SEND"], lower=["P8", "1", "IN"], target=[2, 3]),
            dict(upper=["P1", "2", "RETURN"], lower=["P8", "2", "COMMON"], target=[-1, 5]),
        ],
    )


class Links(unittest.TestCase):
    def setUp(self):
        self.s = example()

    def result(self):
        return links.fit([1.0, 1.1], [1.0, 1.2], self.s)

    def test_assembly_transforms(self):
        self.assertEqual(links.place((12, 17), self.s["upper"]), (2, 3))
        self.assertEqual(links.place((38, 51), self.s["lower"]), (2, 3))
        self.assertEqual(links.place((36, 48), self.s["lower"]), (-1, 5))
        for field, value in [("mirror_x", 0), ("rotation", 45)]:
            with self.assertRaises(ValueError):
                links.place((10, 20), dict(self.s["upper"], **{field: value}))

    def test_boundary_and_limiting_small_hole(self):
        self.assertAlmostEqual(self.result()["plumb_margin_mm"], 0.05)
        self.s["assembly_error"] = 0.2
        self.assertFalse(self.result()["pass_check"])
        self.s["lower"]["bore_minus"] = 0.43
        self.s["assembly_error"] = 0
        self.assertFalse(self.result()["pass_check"])

    def test_tilt_must_clear_both_faces_and_angle_limit(self):
        self.s.update(assembly_error=0.31, max_tilt_deg=1)
        self.assertFalse(self.result()["pass_check"])
        self.s["max_tilt_deg"] = 4
        row = self.result()
        self.assertTrue(row["pass_check"])
        self.assertAlmostEqual(row["centred_tilt_deg"], 2.685984, places=4)
        self.s.update(gap_min=0.5, max_tilt_deg=30)
        self.assertLess(self.result()["tilted_margin_mm"], 0)
        self.assertFalse(self.result()["pass_check"])

    def test_invalid_numbers_and_repeated_fields(self):
        for key, value in [
            ("wire_max", True),
            ("assembly_error", -1),
            ("gap_min", float("inf")),
            ("max_tilt_deg", 90),
        ]:
            with self.assertRaises(ValueError):
                links.fit([1, 1], [1, 1], dict(self.s, **{key: value}))
        self.s["lower"]["bore_minus"] = 1.1
        with self.assertRaises(ValueError):
            self.result()
        with self.assertRaises(ValueError):
            links.unique([("links", 1), ("links", 2)])

    @unittest.skipUnless(importlib.util.find_spec("pcbnew"), "Use KiCad 10 Python")
    def test_native_round_trip(self):
        import pcbnew as k

        with TemporaryDirectory() as folder:
            a, b, m = (Path(folder) / n for n in ("a.kicad_pcb", "b.kicad_pcb", "links.json"))

            def run():
                m.write_text(json.dumps(self.s))
                return links.check(k, a, b, m)

            for case in (
                "ok",
                "smd",
                "npth",
                "wrong_net",
                "moved",
                "join",
                "paste",
                "closed_mask",
                "stale",
                "repeat",
                "no_source",
            ):
                with self.subTest(case=case):
                    self.s = example()
                    make_board(k, a, "P1", [(12, 17), (9, 15)], ["SEND", "RETURN"], case)
                    make_board(k, b, "P8", [(38, 51), (36, 48)], ["IN", "COMMON"], "ok")
                    self.s["upper"]["sha256"] = links.digest(a)
                    self.s["lower"]["sha256"] = links.digest(b)
                    if case == "stale":
                        a.write_bytes(a.read_bytes() + b" ")
                    if case == "repeat":
                        self.s["links"] *= 2
                    if case == "no_source":
                        self.s["source"] = ""
                    if case == "join":
                        self.s["links"][1]["upper"][2] = "SEND"
                    if case == "ok":
                        self.assertEqual(run()["status"], "PASS")
                        self.s["wire_max"] = 1
                        self.assertEqual(run()["status"], "REVIEW")
                    else:
                        with self.assertRaises(ValueError):
                            run()


def make_board(k, path, ref, locations, names, case):
    board = k.BOARD()
    fp = k.FOOTPRINT(board)
    fp.SetReference(ref)
    board.Add(fp)
    nets = []
    for index, ((x, y), name) in enumerate(zip(locations, names), 1):
        net = k.NETINFO_ITEM(board, "OTHER" if case == "wrong_net" else name)
        board.Add(net)
        nets.append(net)
        pad = k.PAD(fp)
        fp.Add(pad)
        attr = {"smd": k.PAD_ATTRIB_SMD, "npth": k.PAD_ATTRIB_NPTH}.get(case, k.PAD_ATTRIB_PTH)
        pad.SetAttribute(attr)
        layers = k.PAD.PTHMask()
        if case == "paste":
            layers.AddLayer(k.F_Paste)
        pad.SetLayerSet(k.PAD.SMDMask() if case == "smd" else layers)
        pad.SetNumber(str(index))
        pad.SetNet(nets[0] if case == "join" else net)
        pad.SetPosition(k.VECTOR2I(k.FromMM(x), k.FromMM(y + (case == "moved"))))
        pad.SetShape(k.PAD_SHAPE_CIRCLE)
        pad.SetSize(k.VECTOR2I(1700000, 1700000))
        if case == "closed_mask":
            pad.SetLocalSolderMaskMargin(k.FromMM(-0.4))
        if case != "smd":
            pad.SetDrillSize(k.VECTOR2I(1000000, 1000000))
    k.SaveBoard(str(path), board)
