"""Synthetic native project. The original bytes and private annotations stay local."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

spec = importlib.util.spec_from_file_location(
    "drc_preflight",
    Path(__file__).resolve().parents[1] / "skills/pcb-routing/scripts/drc_preflight.py",
)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class Preflight(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.pro = self.root / "demo.kicad_pro"
        self.pcb = self.pro.with_suffix(".kicad_pcb")
        self.dru = self.pro.with_suffix(".kicad_dru")
        self.out = self.root / "review"
        self.rules = {"clearance": "error", "skew_out_of_range": "warning", "missing_courtyard": "ignore"}
        self.settings = {
            "rule_severities": self.rules,
            "drc_exclusions": ["clearance|private-id", ["clearance|private-id", "private note"],
                               ["private-label|foo", "private note"]],
        }
        self.save()
        self.pcb.write_bytes(b"(kicad_pcb)")
        self.dru.write_bytes(b"(version 1)")

    def save(self):
        self.pro.write_text(json.dumps({"board": {"design_settings": self.settings}, "other": 1}))

    def invoke(self, code, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            actual = check.main([str(self.pro), *map(str, args)])
        self.assertEqual(code, actual)
        self.assertNotIn("private", out.getvalue() + err.getvalue())
        if code == 2:
            self.assertEqual("", out.getvalue())
        else:
            return json.loads(out.getvalue())

    def test_review_is_separate_and_retains_other_checks(self):
        before = {p: p.read_bytes() for p in self.root.iterdir()}
        report = self.invoke(1, "--review-copy", self.out)
        self.assertEqual(report["exclusions_by_rule"], {"clearance": 2, "<unclassified>": 1})
        self.assertEqual(report["exclusion_count"], 3)
        self.assertEqual(report["ignored_rules"], ["missing_courtyard"])
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        for p in (self.pcb, self.dru):
            self.assertEqual(before[p], (self.out / p.name).read_bytes())
        staged = json.loads((self.out / self.pro.name).read_text())
        self.assertEqual(staged["other"], 1)
        settings = staged["board"]["design_settings"]
        self.assertEqual(settings["drc_exclusions"], [])
        self.assertEqual(settings["rule_severities"], {**self.rules, "missing_courtyard": "warning"})
        self.assertFalse(self.out.stat().st_mode & 0o077)

    def test_exclusions_alone_count_and_clean_copy_can_omit_dru(self):
        self.rules["missing_courtyard"] = "warning"
        self.save()
        self.assertEqual(self.invoke(1)["ignored_rules"], [])
        self.settings["drc_exclusions"] = []
        self.save()
        self.dru.unlink()
        self.assertEqual(self.invoke(0, "--review-copy", self.out)["staged"], [".kicad_pro", ".kicad_pcb"])

    def test_incomplete_malformed_or_duplicate_input_fails_closed(self):
        for data in ('{}', '{"private":', '{"board":{},"board":{}}'):
            self.pro.write_text(data)
            self.invoke(2)
        self.rules["clearance"] = "private status"
        self.save()
        self.invoke(2)

    def test_collisions_missing_board_and_links(self):
        self.out.mkdir()
        self.invoke(2, "--review-copy", self.out)
        self.out.rmdir()
        self.pcb.unlink()
        self.invoke(2, "--review-copy", self.out)
        self.pcb.symlink_to(self.pro)
        self.invoke(2, "--review-copy", self.out)
        self.pcb.unlink()
        self.pcb.write_bytes(b"board")
        self.dru.unlink()
        self.dru.symlink_to(self.root / "absent")
        self.invoke(2, "--review-copy", self.out)
        self.dru.unlink()
        link = self.root / "link"
        link.symlink_to(self.root, target_is_directory=True)
        self.invoke(2, "--review-copy", link / "review")
        self.assertFalse(self.out.exists())
