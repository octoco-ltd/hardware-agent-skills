"""Reference reconciliation for an invented manufacturing variant."""

import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).parents[1] / "skills/schematic-bom-review/scripts/check_population.py"
SPEC = importlib.util.spec_from_file_location("population", SCRIPT)
pop = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pop)


class Population(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "machine.csv"
        self.machine = {"R81", "R82", "D38"}
        self.groups = dict(machine=self.machine, hand={"J91"}, dnp={"C73"}, excluded={"TP42"})

    def read(self, data, grouped=True):
        self.path.write_text(data, encoding="utf-8-sig")
        return pop.read_csv(self.path, grouped)

    def test_grouped_bom_and_single_picks(self):
        bom = self.read('Designator,Quantity\n"R81, R82",2\nD38,1\n')
        picks = self.read("Ref,Side\nD38,Top\nR82,Bottom\nR81,Top", grouped=False)
        self.assertEqual(pop.compare(self.groups, bom, picks)["status"], "PASS")

    def test_duplicate_bad_quantity_and_ambiguous_fields(self):
        for data in [
            'Reference,Qty\n"R81, R82",1',
            "Designator\nR81\nR81",
            'Designator\n"R81, R81"',
            "Designator,Ref\nR81,D38",
            "Ref,Side\nR81",
            "Ref\nR?",
            'Ref\n"R81,"',
        ]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.read(data)
        with self.assertRaises(ValueError):
            self.read('Ref\n"R81,R82"', grouped=False)

    def test_omitted_from_both_even_with_equal_counts(self):
        wrong = {"R81", "R82", "J91"}
        row = pop.compare(self.groups, wrong, wrong)
        self.assertEqual(row["status"], "REVIEW")
        self.assertEqual(row["missing_both"], ["D38"])
        self.assertEqual(row["extra_cpl"], ["J91"])

    def test_independent_differences(self):
        row = pop.compare(self.groups, {"R81", "D38", "C73"}, {"R82", "D38", "TP42"})
        self.assertEqual(row["missing_both"], [])
        self.assertEqual(row["missing_bom"], ["R82"])
        self.assertEqual(row["missing_cpl"], ["R81"])
        self.assertEqual(row["extra_bom"], ["C73"])
        self.assertEqual(row["extra_cpl"], ["TP42"])

    @unittest.skipUnless(importlib.util.find_spec("pcbnew"), "Use KiCad 10 Python")
    def test_native_flags(self):
        import pcbnew as k

        board = k.BOARD()
        for role, refs in self.groups.items():
            for ref in sorted(refs):
                f = k.FOOTPRINT(board)
                f.SetReference(ref)
                f.SetExcludedFromBOM(role == "excluded")
                f.SetExcludedFromPosFiles(role in ("hand", "excluded"))
                f.SetDNP(role == "dnp")
                board.Add(f)
        path = str(self.path.with_suffix(".kicad_pcb"))
        k.SaveBoard(path, board)
        board = k.LoadBoard(path)
        self.assertEqual(pop.inventory(board), self.groups)
        f = board.FindFootprintByReference("D38")
        f.SetExcludedFromBOM(True)
        with self.assertRaisesRegex(ValueError, "excluded from BOM"):
            pop.inventory(board)
        f.SetExcludedFromBOM(False)
        f.SetReference("TP42")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            pop.inventory(board)
        board.AddVariant("unresolved")
        with self.assertRaisesRegex(ValueError, "variants"):
            pop.inventory(board)
