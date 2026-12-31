import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/firmware-bringup/scripts/sources.py"
PAGES = ("ACME1 datasheet", "CTRL1 (20h) reset value 0x07, ODR[3:0] rate", "Start-up time 50 ms")


def pdf(pages):
    """A PDF with one line of text on each page."""
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(len(pages)))
    objects = ["<</Type/Catalog/Pages 2 0 R>>",
               f"<</Type/Pages/Count {len(pages)}/Kids[{kids}]>>"]
    for i, text in enumerate(pages):
        line = text.replace("(", r"\(").replace(")", r"\)")
        stream = f"BT /F 12 Tf 50 700 Td ({line}) Tj ET"
        objects += [
            f"<</Type/Page/Parent 2 0 R/MediaBox[0 0 600 800]/Contents {4 + 2 * i} 0 R"
            "/Resources<</Font<</F<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>>>>>>>",
            f"<</Length {len(stream)}>>stream\n{stream}\nendstream"]
    body, offsets = "%PDF-1.4\n", []
    for number, content in enumerate(objects, 1):
        offsets.append(len(body))
        body += f"{number} 0 obj\n{content}\nendobj\n"
    table = "".join(f"{offset:010} 00000 n \n" for offset in offsets)
    return (f"{body}xref\n0 {len(objects) + 1}\n0000000000 65535 f \n{table}"
            f"trailer<</Size {len(objects) + 1}/Root 1 0 R>>\nstartxref\n{len(body)}\n%%EOF\n")


@unittest.skipUnless(shutil.which("pdftotext"), "needs pdftotext (Poppler)")
class SourcesTest(unittest.TestCase):
    def check(self, code, name="driver.c", **entry):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "acme1.pdf").write_text(pdf(PAGES))
            document = {"document": "ACME1 datasheet", "revision": "Rev 4", "pdf": "acme1.pdf"}
            (root / "sources.json").write_text(json.dumps({"DS": {**document, **entry}}))
            (root / name).write_text(code)
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(root / "sources.json"), str(root / name)],
                text=True, capture_output=True)

    def test_value_with_its_page(self):
        result = self.check('#define CTRL1 0x20 /* [DS p.2 "CTRL1 (20h)"] */\n')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 lines with values, 1 sources looked up, 0 open", result.stdout)

    def test_words_that_the_page_does_not_say(self):
        for tag in ('[DS p.3 "CTRL1 (20h)"]', '[DS p.2 "CTRL2 (21h)"]', '[DS p.2 "reset 0x08"]'):
            with self.subTest(tag=tag):
                result = self.check(f"#define CTRL1 0x20 /* {tag} */\n")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("doesn't say", result.stdout)

    def test_words_that_only_look_like_the_page(self):
        for tag, says in (('[DS p.3 "0 ms"]', "doesn't say"), ('[DS p.3 "=>"]', "too short"),
                          ('[DS p.2 "20h reset"]', "not together"),
                          ('[DS p.2 "0h) reset"]', "doesn't say"),
                          ('[DS p.3 "Start-up time 5"]', "doesn't say"),
                          ('[DS p.2 "rate reset"]', "not together")):
            with self.subTest(tag=tag):
                result = self.check(f"#define CTRL1 0x20 /* {tag} */\n")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(says, result.stdout)

    def test_spacing_does_not_matter(self):
        result = self.check('#define WAIT 50 /* [DS p.3 "time 50ms"] */\n')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_source_that_can_not_be_read(self):
        result = self.check('/* [DS p.2 "CTRL1"] */\n#define A 0x20 /* [DS p.2 CTRL1] */\n')
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("driver.c:2: this source can't be read", result.stdout)

    def test_value_without_source(self):
        for code in ("#define CTRL1 0x20", "reg |= 1u << 7;", "static const int WAIT_MS = 50;",
                     "write(dev, 0x20, 0x07);", "const WAIT_MS: u32 = 50;",
                     "TIM1->CCMR1 = 6U << TIM_CCMR1_OC1M_Pos;", "DMAMUX1_Channel0->CCR = 5;",
                     "RCC->PLLCFGR |= RCC_PLLCFGR_PLLREN | (85U << RCC_PLLCFGR_PLLN_Pos);",
                     "hi2c.Init.Timing = 1200;", "static const struct limit five = {.max = 5000};"):
            with self.subTest(code=code):
                result = self.check(code + "\n")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("driver.c:1: no source", result.stdout)

    def test_arithmetic_is_no_register_value(self):
        for code in ("const float volts = (float)code / 1000.0f;", "TIM1->ARR = period - 1U;",
                     "RCC->CR |= RCC_CR_PLLON;", "TIM1->SR = 0;", "int rows = count * 4;",
                     "cursor = found + 12;", "if (chip->state == 5) stop();"):
            with self.subTest(code=code):
                result = self.check(f"#define CTRL1 0x20 /* [DS p.2 \"CTRL1\"] */\n\n{code}\n")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_document_read_elsewhere_is_counted_apart(self):
        result = self.check('#define CTRL1 0x20 /* [DS p.2 "CTRL1 (20h)"] */\n', pdf=None,
                            read="SheetsData, 31 December 2026")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 sources looked up, 1 read elsewhere and not looked up", result.stdout)

    def test_device_tree(self):
        for code in ("current-microamp = <40000>;", "reg = <0x6b>;", "jedec-id = [ef aa 23];"):
            with self.subTest(code=code):
                result = self.check(f"charger {{\n\t{code}\n}};\n", name="board.dtsi")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("board.dtsi:2: no source", result.stdout)
                self.assertIn("1 lines with values", result.stdout)
        plain = '#size-cells = <0>;\nstatus = "okay";\npinctrl-0 = <&i2c1_default>;\nreg = <1>;\n'
        self.assertEqual(self.check(plain, name="board.dts").returncode, 2, "nothing to look up")

    def test_brackets_in_quoted_words(self):
        code = '#define RATE (5 << 4) /* [DS p.2 "ODR[3:0]"] */\n'
        self.assertEqual(self.check(code).returncode, 0)

    def test_tag_covers_its_block_and_no_more(self):
        block = '/* [DS p.2 "CTRL1 (20h)"] */\n#define CTRL1 0x20\n#define MASK 0x0F\n'
        self.assertEqual(self.check(block).returncode, 0)
        result = self.check(block + "\n#define OTHER 0x33\n")
        self.assertIn("driver.c:5: no source", result.stdout)
        self.assertIn("1 open", result.stdout)

    def test_own_and_open_values(self):
        self.assertEqual(self.check("#define N 3 // [own: three tries]\n").returncode, 0)
        result = self.check("#define T 0x32 // [open: after a soft reset?]\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("open: after a soft reset?", result.stdout)

    def test_text_is_neither_a_value_nor_a_comment(self):
        code = 'puts("0x20 // [own: x]");\n#define CTRL1 0x20 // [own: y]\n'
        self.assertEqual(self.check(code).returncode, 0)

    def test_python_driver(self):
        self.assertEqual(self.check('CTRL1 = 0x20  # [DS p.2 "CTRL1"]\n', "driver.py").returncode, 0)

    def test_page_nobody_could_open_is_not_checked(self):
        result = self.check('#define CTRL1 0x20 /* [DS p.2 "CTRL1"] */\n', pdf="absent.pdf")
        self.assertEqual(result.returncode, 1)
        self.assertIn("nobody checked p. 2", result.stdout)

    def test_no_verdict(self):
        for code, entry in (("int main(void) { return 0; }\n", {}),
                            ("#define CTRL1 0x20\n", {"revision": ""})):
            with self.subTest(code=code):
                self.assertEqual(self.check(code, **entry).returncode, 2)


if __name__ == "__main__":
    unittest.main()
