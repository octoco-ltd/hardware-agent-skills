"""Independent synthetic Gerber data, no local project required."""

from collections import Counter
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

spec = importlib.util.spec_from_file_location(
    "zone_plots",
    Path(__file__).resolve().parents[1] / "skills/pcb-routing/scripts/check_zone_plots.py",
)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


TRIANGLE = ((10, 20), (100, 20), (100, 200))
REGION = "G36*\nX10Y-20D02*\nG01*\nX100Y-20D01*\nX100Y-200D01*\nX10Y-20D01*\nG37*\n"


def plot(layer="L1,Top", body=REGION):
    return (f"%TF.FileFunction,Copper,{layer}*%\n%TF.FilePolarity,Positive*%\n"
            "%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\n" + body + "M02*\n")


class ZonePlots(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.front = self.root / "demo-F_Cu.gbr"
        self.back = self.root / "demo-B_Cu.gbr"
        self.front.write_text(plot())
        self.back.write_text(plot("L2,Bot", "X1Y-3D03*\n"))
        self.stack = [
            dict(zones=1, disabled=0, unfilled=0, fills=Counter([TRIANGLE])),
            dict(zones=0, disabled=0, unfilled=0, fills=Counter()),
        ]

    def rows(self):
        return check.compare(self.stack, self.root, "demo")

    def test_correct_plot_and_unzoned_back(self):
        self.assertEqual([row["errors"] for row in self.rows()], [[], []])

    def test_missing_copper_despite_pads_or_unrelated_regions(self):
        for body in ("X1Y-3D03*\n", REGION.replace("Y-200", "Y-201")):
            self.front.write_text(plot(body=body))
            self.assertIn("saved_copper_missing", self.rows()[0]["errors"])
        self.front.write_text(plot())
        self.stack[0]["fills"][TRIANGLE] += 1
        self.assertEqual(self.rows()[0]["missing_contours"], 1)

    def test_missing_empty_truncated_wrong_or_ambiguous_plot(self):
        self.back.unlink()
        self.assertTrue(self.rows()[1]["errors"])
        for invalid in ("", plot(body=""), plot("L2,Bot"), plot().replace("%MOMM*%", ""),
                        plot().replace("G37*", ""), plot().replace("M02*", ""),
                        plot().replace("G36*", "G36*\nG36*"), plot().replace("LPD", "LPC"),
                        plot().replace("X10Y-20D01", "X11Y-20D01"), plot() + plot()):
            self.front.write_text(invalid)
            self.assertTrue(self.rows()[0]["errors"])

    def test_matching_contours_without_fill_marker(self):
        self.stack[0]["disabled"] = 1
        front = self.rows()[0]
        self.assertEqual(front["missing_contours"], 0)
        self.assertEqual(front["errors"], ["missing_fill_marker"])

    def test_missing_cache_even_when_gerber_is_present(self):
        def stack():
            return SimpleNamespace(CuStack=lambda: [0, 2])

        board = SimpleNamespace(
            GetEnabledLayers=stack, GetCopperLayerCount=lambda: 2, GetFootprints=list,
            Zones=lambda: [
                SimpleNamespace(GetIsRuleArea=lambda: True),
                SimpleNamespace(GetIsRuleArea=lambda: False, GetLayerSet=stack,
                                IsFilled=lambda: True, HasFilledPolysForLayer=lambda layer: False),
            ],
        )
        self.stack = check.snapshot(board)
        self.assertEqual([row["zones"] for row in self.stack], [1, 1])
        self.assertTrue(all("unfilled_zone" in row["errors"] for row in self.rows()))
