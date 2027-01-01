"""What KiCad's Python interface does without saying so. SCRIPTING.md tells how to avoid it."""

import unittest

try:
    import pcbnew
except ImportError:
    pcbnew = None


@unittest.skipUnless(pcbnew, "needs KiCad's Python")
class Traps(unittest.TestCase):
    def test_copper_mask_is_shared(self) -> None:
        copy = pcbnew.LSET(pcbnew.LSET.AllCuMask())
        copy.RemoveLayer(pcbnew.F_Cu)
        self.assertTrue(pcbnew.LSET.AllCuMask().Contains(pcbnew.F_Cu), "a copy leaves the original alone")
        mask = pcbnew.LSET.AllCuMask()
        mask.RemoveLayer(pcbnew.F_Cu)
        try:
            self.assertFalse(pcbnew.LSET.AllCuMask().Contains(pcbnew.F_Cu), "no longer shared: update SCRIPTING.md")
        finally:
            mask.AddLayer(pcbnew.F_Cu)

    def test_box_of_a_pad_ignores_the_clearance(self) -> None:
        board = pcbnew.BOARD()
        part = pcbnew.FOOTPRINT(board)
        board.Add(part)
        pad = pcbnew.PAD(part)
        pad.SetShape(pcbnew.PAD_SHAPE_RECT)
        pad.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(2), pcbnew.FromMM(1)))
        pad.SetLayerSet(pad.SMDMask())
        part.Add(pad)
        shape = pad.GetEffectiveShape(pcbnew.F_Cu)
        clearance = pcbnew.FromMM(0.2)
        self.assertEqual(shape.BBox(clearance).GetWidth(), pcbnew.FromMM(2), "now heeded: update SCRIPTING.md")
        box = shape.BBox()
        box.Inflate(clearance)
        self.assertEqual(box.GetWidth(), pcbnew.FromMM(2.4))


if __name__ == "__main__":
    unittest.main()
