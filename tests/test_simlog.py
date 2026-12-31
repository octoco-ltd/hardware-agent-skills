from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/firmware-simulation/scripts/simlog.py"
# Lines as Renode 1.17.1 and QEMU 8.2.2 wrote them.
RENODE = """\
[06:34:22.1709] [INFO] System bus created.
[07:05:31.4317]  [WARNING] timer1: Unhandled write to offset 0x44. Unhandled bits: [15] when writing value 0x8000. Tags: Main Output Enable (MOE) (0x1).
[06:34:23.6302] [WARNING] sysbus: [cpu: 0x800000C] WriteDoubleWord of value 0x1 to an unimplemented register DAC:CR (0x40007400) generated from SVD
[06:34:23.6316] [WARNING] sysbus: [cpu: 0x8000010] Invalid ReadDoubleWord from an unimplemented write-only register DAC:SWTRIGR (0x40007404), returning a value from SVD: 0x0
[06:34:23.6416] [WARNING] sysbus: [cpu: 0x8000026] ReadDoubleWord from non existing peripheral at 0x5FFF0004.
"""
QEMU = """\
DAC: unimplemented device write (size 4, offset 0x000, value 0x00000001)
DAC: unimplemented device read  (size 4, offset 0x004)
Invalid write at addr 0x5FFF0000, size 4, region '(null)', reason: rejected
stm32f2xx_usart_read: Bad offset 0x1c
timer[1]: unimplemented device write (size 4, offset 0x044, value 0x00008000)
"""
# Wordings that no pattern reads.
OTHER = """\
[06:34:23.6302] [WARNING] cpu/uart4: Unsupported stop bits
some_device: mode 3 is not implemented
"""


class SimulatorLogTest(unittest.TestCase):
    def run_log(self, text, *options):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "run.log"
            path.write_text(text)
            return subprocess.run([sys.executable, str(SCRIPT), str(path), *options], text=True,
                                  capture_output=True)

    def test_renode(self):
        result = self.run_log(RENODE)
        self.assertEqual(result.returncode, 1, result.stderr)
        for line in ("timer1: write to offset 0x44, 1 times [Main Output Enable (MOE) (0x1)]",
                     "DAC: write, 1 times [CR]", "DAC: read, 1 times [SWTRIGR]",
                     "0x5FFF0004: read, 1 times"):
            self.assertIn(f"MISSING {line}\n", result.stdout)
        self.assertIn("4 not looked at", result.stdout)

    def test_qemu(self):
        result = self.run_log(QEMU)
        self.assertEqual(result.returncode, 1, result.stderr)
        for line in ("DAC: write, 1 times [0x000]", "DAC: read, 1 times [0x004]",
                     "0x5FFF0000: write, 1 times", "stm32f2xx_usart: read, 1 times [0x1c]",
                     "timer[1]: write, 1 times [0x044]"):
            self.assertIn(f"MISSING {line}\n", result.stdout)

    def test_known_peripherals_are_listed_but_pass(self):
        result = self.run_log(RENODE, "--known", "timer1", "--known", "DAC",
                              "--known", "0x5FFF0004")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("known   timer1", result.stdout)

    def test_line_that_no_pattern_reads_is_listed(self):
        result = self.run_log(RENODE + OTHER, "--known", "timer1", "--known", "DAC",
                              "--known", "0x5FFF0004")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("MISSING uart4: Unsupported stop bits, 1 times", result.stdout)
        self.assertIn("MISSING some_device: mode 3 is not implemented, 1 times", result.stdout)

    def test_each_file_has_to_be_a_log(self):
        with tempfile.TemporaryDirectory() as root:
            good, empty = Path(root) / "good.log", Path(root) / "empty.log"
            good.write_text(RENODE.splitlines()[0])
            empty.write_text("")
            result = subprocess.run([sys.executable, str(SCRIPT), str(good), str(empty)], text=True,
                                    capture_output=True)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("empty.log", result.stderr)

    def test_clean_run(self):
        self.assertEqual(self.run_log(RENODE.splitlines()[0]).returncode, 0)

    def test_empty_or_foreign_log_is_no_pass(self):
        for text in ("", "all tests passed\n"):
            with self.subTest(text=text):
                self.assertEqual(self.run_log(text).returncode, 2)


if __name__ == "__main__":
    unittest.main()
