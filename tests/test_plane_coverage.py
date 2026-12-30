"""Artificial tracks, plane cuts, solder lands and vias in millimetres."""

import importlib.util
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import shapely as sh

spec = importlib.util.spec_from_file_location(
    "plane_coverage",
    Path(__file__).resolve().parents[1]
    / "skills/pcb-routing/scripts/plane_coverage.py",
)
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)


class TestPlaneCoverage(unittest.TestCase):
    def test_plane_split_and_own_openings(self):
        plane = sh.union_all([sh.box(1, -1, 4, 1), sh.box(6, -1, 9.5, 1)])
        terminals = [("via", (10, 0), 0.3), ("pth", (0, 0), 0.8)]
        row = pc.measure([((10, 0), (0, 0))], plane, terminals, 0.2)
        self.assertEqual(row["covered_mm"], 6.5)
        self.assertAlmostEqual(row["own_via_mm"], 0.5)
        self.assertAlmostEqual(row["own_pth_mm"], 1)
        self.assertAlmostEqual(row["outside_mm"], 2)
        self.assertEqual(row["outside_spans_mm"], [[[6, 0], [4, 0]]])

    def test_bend_and_nearby_return_to_same_opening(self):
        lines = [((0.1, 0), (0.1, 2)), ((0, 0), (0.1, 0)), ((0, 0.1), (0, 0.5))]
        row = pc.measure(lines, sh.Polygon(), [("via", (0, 0), 0.5)], 0)
        self.assertAlmostEqual(row["own_via_mm"], 0.1 + math.sqrt(0.24), delta=0.00002)
        self.assertGreaterEqual(row["outside_mm"], 0.4 + 2 - math.sqrt(0.24))
        self.assertFalse(row["reference_zone_present"])

    def test_aperture_does_not_erase_extra_gap(self):
        row = pc.measure(
            [((0, 0), (10, 0))],
            sh.box(3, -1, 10, 1),
            [("pth", (0, 0), 0.8), ("via", (2, 0.1), 0.5)],
            0.2,
        )
        self.assertAlmostEqual(row["outside_mm"], 2)
        self.assertAlmostEqual(row["own_via_mm"], 0)
        self.assertAlmostEqual(row["own_pth_mm"], 1)

    def test_holes_and_fractured_contours(self):
        frame = [(0, 0), (10, 0), (10, 10), (0, 10)]
        hole = [(4, 4), (4, 6), (6, 6), (6, 4)]
        joined = [(0, 0), *hole, (4, 4), *frame]
        for contour in ((frame, [hole]), (joined, [])):
            with self.subTest(contour=contour):
                plane = pc.filled([contour])
                row = pc.measure([((0, 5), (10, 5))], plane, [], 0.2)
                self.assertAlmostEqual(row["covered_mm"], 8)
                self.assertAlmostEqual(row["outside_mm"], 2)

    def test_valid_and_invalid_inputs(self):
        route = [((0, 0), (1, 1))]
        plane = sh.box(-1, -1, 2, 2)
        result = pc.measure(route, plane, [], 0)
        self.assertEqual(result["outside_mm"], 0)
        self.assertAlmostEqual(result["covered_mm"], math.sqrt(2))
        for lines, clearance in (
            ([], 0.2),
            (route, -1),
            (route, math.nan),
            (route * 2, 0.2),
            ([((0, 0), (0, 0))], 0.2),
        ):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                pc.measure(lines, plane, [], clearance)
        with self.assertRaises(ValueError):
            pc.filled([([(0, 0), (1, 1), (1, 0), (0, 1)], [])])

    @unittest.skipUnless(importlib.util.find_spec("pcbnew"), "Use KiCad 10 Python")
    def test_saved_two_layer_board(self):
        import pcbnew as k

        with TemporaryDirectory() as folder:
            path = str(Path(folder) / "test.kicad_pcb")
            k.SaveBoard(path, synthetic(k))
            b = k.LoadBoard(path)
            r = pc.inspect(b, k, "RETURN", ["CLOCK"], 0.25)
            front, back = (r["signals"]["CLOCK"][name] for name in ("F.Cu", "B.Cu"))
            self.assertEqual(front["covered_mm"], 8)
            self.assertEqual(front["own_via_mm"], 0.5)
            self.assertEqual(front["outside_mm"], 1.5)
            self.assertEqual(back["covered_mm"], 0)
            self.assertFalse(back["reference_zone_present"])
            self.assertTrue(r["review"])
            for ref, nets in (
                ("RETURN", ["CLOCK", "missing"]),
                ("CLOCK", ["CLOCK"]),
                ("wrong", ["CLOCK"]),
                ("RETURN", []),
            ):
                with self.assertRaises(ValueError):
                    pc.inspect(b, k, ref, nets, 0.25)
            fp = k.FOOTPRINT(b)
            fp.SetReference("P1")
            b.Add(fp)
            pad = k.PAD(fp)
            pad.SetAttribute(k.PAD_ATTRIB_PTH)
            pad.SetPosition(k.VECTOR2I(k.FromMM(8.75), k.FromMM(1)))
            pad.SetSize(k.VECTOR2I(k.FromMM(0.5), k.FromMM(0.5)))
            pad.SetDrillSize(k.VECTOR2I(k.FromMM(0.2), k.FromMM(0.2)))
            pad.SetNumber("1")
            pad.SetShape(k.PAD_SHAPE_CIRCLE)
            pad.SetNet(b.FindNet("CLOCK"))
            fp.Add(pad)
            r = pc.inspect(b, k, "RETURN", ["CLOCK"], 0.25)
            self.assertEqual(r["signals"]["CLOCK"]["F.Cu"]["own_pth_mm"], 1)
            self.assertEqual(r["signals"]["CLOCK"]["F.Cu"]["outside_mm"], 0.5)
            pad.SetShape(k.PAD_SHAPE_RECT)
            r = pc.inspect(b, k, "RETURN", ["CLOCK"], 0.25)
            self.assertEqual(r["signals"]["CLOCK"]["F.Cu"]["outside_mm"], 1.5)
            self.assertTrue(any("P1.1" in issue for issue in r["review"]))
            for zone in b.Zones():
                zone.SetIsFilled(False)
            with self.assertRaisesRegex(ValueError, "Unfilled"):
                pc.inspect(b, k, "RETURN", ["CLOCK"], 0.25)
            b.SetCopperLayerCount(4)
            with self.assertRaisesRegex(ValueError, "Two enabled"):
                pc.inspect(b, k, "RETURN", ["CLOCK"], 0.25)


def synthetic(k):
    board = k.BOARD()
    board.SetCopperLayerCount(2)
    ref = k.NETINFO_ITEM(board, "RETURN")
    signal = k.NETINFO_ITEM(board, "CLOCK")
    board.Add(ref)
    board.Add(signal)
    z = k.ZONE(board)
    z.SetNet(ref)
    z.SetLayer(k.B_Cu)
    chain = k.SHAPE_LINE_CHAIN()
    for x, y in [(0, 0), (8, 0), (8, 2), (0, 2)]:
        chain.Append(k.VECTOR2I(k.FromMM(x), k.FromMM(y)))
    chain.SetClosed(True)
    z.AddPolygon(chain)
    shape = k.SHAPE_POLY_SET()
    shape.AddOutline(chain)
    z.SetFilledPolysList(k.B_Cu, shape)
    z.SetIsFilled(True)
    board.Add(z)
    for side in (k.F_Cu, k.B_Cu):
        line = k.PCB_TRACK(board)
        line.SetNet(signal)
        line.SetLayer(side)
        line.SetStart(k.VECTOR2I(0, k.FromMM(1)))
        line.SetEnd(k.VECTOR2I(k.FromMM(10), k.FromMM(1)))
        line.SetWidth(k.FromMM(0.1))
        board.Add(line)
    via = k.PCB_VIA(board)
    via.SetPosition(k.VECTOR2I(k.FromMM(10), k.FromMM(1)))
    via.SetLayerPair(k.F_Cu, k.B_Cu)
    via.SetWidth(k.FromMM(0.5))
    via.SetDrill(k.FromMM(0.2))
    via.SetNet(signal)
    board.Add(via)
    return board
