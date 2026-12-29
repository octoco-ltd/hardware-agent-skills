import unittest
from pathlib import Path

from scripts.validate import ROOT, check_link, links, skill_body


class ValidationTest(unittest.TestCase):
    def test_frontmatter(self):
        path = Path("skills/test-skill/SKILL.md")
        for name, description in (
            ("different-name", "Run a test."),
            ("test-skill", "false"),
            ("test-skill", "'  '"),
            ("test-skill", "x" * 1025),
        ):
            with self.subTest(name=name, description=description[:20]):
                with self.assertRaises(ValueError):
                    skill_body(path, f"---\nname: {name}\ndescription: {description}\n---\n\n## Sources\n")

    def test_reference_in_table(self):
        md = "| title |\n| --- |\n| [Guide] |\n\n[Guide]: https://example.org/\n"
        self.assertEqual(links(md, skill=True), {"https://example.org/"})

    def test_unresolved_citation(self):
        with self.assertRaises(ValueError):
            links("See [Missing].\n\n[Other]: https://example.org/", skill=True)

    def test_bad_targets(self):
        for target in ("../outside.md", "missing.md", "#absent", "http://example.org", ""):
            with self.subTest(target=target), self.assertRaises(ValueError):
                check_link(ROOT / "README.md", target)
