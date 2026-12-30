"""Fictional two-face trees with reversible connector pads. Units are mm in fixtures."""

import importlib.util
import itertools
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

spec = importlib.util.spec_from_file_location(
    "oriented_pair",
    Path(__file__).resolve().parents[1] / "skills/pcb-routing/scripts/oriented_pair.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def pt(x, y=0, face=0):
    return (x * 1000000, y * 1000000, face)


def sample(swap=False):
    copper = {}
    for i, net in enumerate(("plus", "minus")):
        y = i * 12
        num = i + 6
        x1, x2 = (0, 4) if i and swap else (4, 0)
        nodes = [pt(0, y), pt(1, y), pt(1, y, 1), pt(3, y, 1), pt(3, y), pt(9, y)]
        copper[net] = {
            "pads": {
                f"J1.A{num}": pt(x1, y),
                f"J1.B{num}": pt(x2, y),
                f"D5.{num}": pt(7, y),
                f"U3.{num}": pt(9, y),
            },
            "edges": list(itertools.pairwise(nodes)),
        }
    return copper


def options():
    return {
        "a": ("J1.A6", "J1.A7"),
        "b": ("J1.B6", "J1.B7"),
        "to": ("U3.6", "U3.7"),
        "via_mm": 0.6,
        "max_path": 10.2,
        "max_skew": 0,
        "max_stub": 5.2,
        "max_link": 5.2,
        "max_vias": 2,
    }


def run(copper=None, **changes):
    opts = options()
    opts.update(changes)
    return module.screen(sample() if copper is None else copper, **opts)


class TestOrientedPair(unittest.TestCase):
    def test_direct_plus_tap_and_inline_pads(self):
        result = run()
        self.assertEqual(result["review"], [])
        a = result["orientations"]["A"]["nets"]["plus"]
        b = result["orientations"]["B"]["nets"]["plus"]
        self.assertEqual(
            (a["total_mm"], a["via_count"], a["stub"]["total_mm"]), (5, 0, 5.2)
        )
        self.assertEqual(
            (b["planar_mm"], b["barrels_mm"], b["total_mm"], b["stub"]["total_mm"]),
            (9, 1.2, 10.2, 0),
        )
        self.assertEqual(result["links"]["plus"], a["stub"])

    def test_equal_net_sums_hide_unequal_paths(self):
        r = run(sample(swap=True))
        for key in ("A", "B"):
            self.assertAlmostEqual(r["orientations"][key]["skew_mm"], 5.2)
            self.assertIn(key + ": unequal active via counts", r["review"])
            self.assertIn(key + ": path skew exceeds limit", r["review"])

    def test_tee_link_longer_than_either_unused_arm(self):
        c = sample()
        for data in c.values():
            a, b, _inline, end = data["pads"]
            y = data["pads"][end][1] // 1000000
            data["pads"][a] = pt(4, y + 2)
            data["pads"][b] = pt(4, y - 2)
            data["edges"] = [
                (pt(4, y), pt(4, y + 2)),
                (pt(4, y - 2), pt(4, y)),
                (pt(9, y), pt(4, y)),
            ]
        r = run(c, max_link=3.5, max_stub=2, max_vias=0)
        self.assertEqual(r["links"]["plus"]["total_mm"], 4)
        self.assertEqual(
            r["review"], [f"{name}: inter-pad link exceeds limit" for name in c]
        )

    def test_limits_independent(self):
        for key, value, issue in [
            ("max_vias", 1, "via count"),
            ("max_stub", 5.1, "unused branch"),
            ("max_path", 10.1, "path exceeds"),
            ("max_link", 5.1, "inter-pad link"),
        ]:
            with self.subTest(key=key):
                issues = run(**{key: value})["review"]
                self.assertEqual(len(issues), 2)
                self.assertTrue(all(issue in text for text in issues))

    def test_bad_limits(self):
        for key, bad in [
            ("via_mm", 0),
            ("max_vias", 1.2),
            ("max_path", math.nan),
            ("max_skew", -1),
            ("max_stub", math.inf),
            ("max_link", math.nan),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                run(**{key: bad})

    def test_bad_mapping(self):
        for changes in [
            {"to": ("U3.7", "U3.6")},
            {"to": ("U3.6", "D5.7")},
            {"a": ("J1.A6", "J1.B7"), "b": ("J1.B6", "J1.A7")},
            {"a": ("J1.B6", "J1.A7")},
            {"a": ("J1.A6", "J9.A7")},
        ]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                run(**changes)
        for label in ("J1.A6", "J1.B6", "U3.6"):
            c = sample()
            del c["plus"]["pads"][label]
            with self.assertRaises(ValueError):
                run(c)

    def test_broken_route_and_extra_copper(self):
        c = sample()
        del c["plus"]["edges"][0]
        with self.assertRaisesRegex(ValueError, "Unrouted"):
            run(c)
        for edge, msg in [
            ((pt(2, 1), pt(3, 1)), "Disconnected"),
            ((pt(5), pt(6)), "overlapping"),
            ((pt(3), pt(3, 0, 1)), "overlapping"),
            ((pt(9), pt(9, 0, 1)), "dangling"),
            ((pt(3), pt(1)), "Cycle"),
            ((pt(3), pt(4, 0, 1)), "Offset"),
            ((pt(3), pt(3, 0, 2)), "layer"),
            ((pt(5, -2), pt(5, 2)), "crossing"),
        ]:
            c = sample()
            c["plus"]["edges"].append(edge)
            with self.subTest(edge=edge), self.assertRaisesRegex(ValueError, msg):
                run(c)

    def test_pad_contacts(self):
        c = sample()
        c["plus"]["contacts"] = [[0, 1], [3, 4, 5], [4, 7, 8]]
        self.assertEqual(run(c)["review"], [])
        c["plus"]["contacts"].append([0, 4])
        with self.assertRaisesRegex(ValueError, "bypasses"):
            run(c)
        del c["plus"]["contacts"]
        c["plus"]["pads"]["D5.6"] = pt(7, 1)
        with self.assertRaisesRegex(ValueError, "off-centre"):
            run(c)

    @unittest.skipUnless(importlib.util.find_spec("pcbnew"), "Run with KiCad 10 Python")
    def test_native_round_trip(self):
        import pcbnew as k

        with TemporaryDirectory() as folder:
            path = str(Path(folder) / "sample.kicad_pcb")
            for case in ("direct", "swap", "missing", "four_layers", "duplicate"):
                with self.subTest(case=case):
                    copper = sample(case == "swap")
                    if case == "missing":
                        del copper["plus"]["edges"][0]
                    board = make_native(k, copper)
                    if case == "four_layers":
                        board.SetCopperLayerCount(4)
                    if case == "duplicate":
                        duplicate = k.FOOTPRINT(board)
                        duplicate.SetReference("J1")
                        board.Add(duplicate)
                    k.SaveBoard(path, board)
                    loaded = k.LoadBoard(path)
                    expected = {
                        "four_layers": "two copper layers",
                        "missing": "Native connectivity",
                        "duplicate": "ambiguous",
                    }
                    if case in expected:
                        with self.assertRaisesRegex(ValueError, expected[case]):
                            module.inspect(loaded, k, list(copper), **options())
                    else:
                        r = module.inspect(loaded, k, list(copper), **options())
                        r.pop("board_thickness_mm")
                        self.assertEqual(r, run(copper))


def make_native(k, copper):
    board = k.BOARD()
    board.SetCopperLayerCount(2)
    components = {}
    for name, data in copper.items():
        net = k.NETINFO_ITEM(board, name)
        board.Add(net)
        for spec, (x, y, _) in data["pads"].items():
            ref, number = spec.split(".")
            if ref not in components:
                fp = k.FOOTPRINT(board)
                fp.SetReference(ref)
                board.Add(fp)
                components[ref] = fp
            fp = components[ref]
            pad = k.PAD(fp)
            pad.SetAttribute(k.PAD_ATTRIB_SMD)
            pad.SetLayerSet(k.PAD.SMDMask())
            pad.SetPosition(k.VECTOR2I(x, y))
            pad.SetSize(k.VECTOR2I(300000, 300000))
            pad.SetNumber(number)
            pad.SetNet(net)
            fp.Add(pad)
        for a, b in data["edges"]:
            if a[2] != b[2]:
                item = k.PCB_VIA(board)
                item.SetPosition(k.VECTOR2I(*a[:2]))
                item.SetLayerPair(k.F_Cu, k.B_Cu)
                item.SetDrill(180000)
                item.SetWidth(360000)
            else:
                item = k.PCB_TRACK(board)
                item.SetLayer(k.B_Cu if a[2] else k.F_Cu)
                item.SetWidth(150000)
                item.SetStart(k.VECTOR2I(*a[:2]))
                item.SetEnd(k.VECTOR2I(*b[:2]))
            item.SetNet(net)
            board.Add(item)
    return board
