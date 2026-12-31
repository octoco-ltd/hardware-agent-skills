"""List the hardware that the firmware used and the simulator doesn't have.

Reads a log of Renode, or of QEMU run with "-d unimp,guest_errors", and groups the lines about
missing registers by peripheral. What is listed was not tested, whatever the tests say.

    python3 simlog.py renode.log
    python3 simlog.py --known flash_controller renode.log*

Renode starts a new file for every "logFile" and numbers the older ones: name them all.

Exit code 0: nothing is missing except what --known names, after somebody looked at it.
1: something else is missing, or a line that looks like it and that this script can't read.
2: one of the files is no log of a run.
"""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys

RENODE = re.compile(r"\[(?:NOISY|DEBUG|INFO|WARNING|ERROR)\] ")
# As Renode 1.17.1 and QEMU 8.2.2 word them. Renode answers a register that it only knows by
# name with the reset value of the maker's register file, so reading it back proves nothing.
MISSING = (
    re.compile(
        r"\] (?:[\w.-]+/)?(?P<where>[\w.-]+): Unhandled (?P<what>\w+ (?:to|from) offset "
        r"0x[0-9A-Fa-f]+)(?:.*?Tags: (?P<bits>.*))?"
    ),
    re.compile(
        r"\] (?:[\w.-]+/)?sysbus: .*?(?P<what>Read|Write)\w* .*?unimplemented (?:[\w-]+ )?"
        r"register (?P<where>\w+):(?P<bits>\w+)"
    ),
    re.compile(
        r"\] (?:[\w.-]+/)?sysbus: .*?(?P<what>Read|Write)\w* .*?non existing peripheral at "
        r"(?P<where>0x[0-9A-Fa-f]+)"
    ),
    re.compile(
        r"^(?P<where>[\w.\[\]-]+): unimplemented device (?P<what>read|write) +"
        r"\(size \d+, offset (?P<bits>0x[0-9a-f]+)"
    ),
    re.compile(r"^Invalid (?P<what>read|write) at addr (?P<where>0x[0-9A-Fa-f]+)"),
    re.compile(
        r"^(?P<where>\w+?)_(?P<what>read|write)\w*: Bad offset (?P<bits>0x[0-9A-Fa-f]+)", re.I
    ),
)
# Both have more wordings than these. A line with one of these words is listed as it stands.
SUSPECT = re.compile(r"unhandled|unimplemented|unsupported|not implemented|not supported|bad offset", re.I)
SPEAKER = re.compile(r"^(?:\[[^\]]*\] +\[\w+\] )?(?:[\w.-]+/)?(?P<where>[\w.\[\]-]+): *(?P<what>.*)")


def missing(lines):
    """Count of each (peripheral, register, bits) that the simulator doesn't have."""
    found = Counter()
    for line in lines:
        for pattern in MISSING:
            if match := pattern.search(line):
                bits = match.groupdict().get("bits") or ""
                found[match["where"], match["what"].lower(), bits.strip().rstrip(".")] += 1
                break
        else:
            if SUSPECT.search(line):
                said = SPEAKER.search(line)
                found[(said["where"], said["what"].strip(), "") if said else ("?", line.strip(), "")] += 1
    return found


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("log", type=Path, nargs="+")
    parser.add_argument("--known", action="append", default=[], metavar="PERIPHERAL",
                        help="looked at, and not part of what is tested; may be repeated")
    args = parser.parse_args()
    found = Counter()
    for log in args.log:
        try:
            text = log.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            print(error, file=sys.stderr)
            return 2
        lacks = missing(text.splitlines())
        if not lacks and not RENODE.search(text):
            print(f"no result: {log} is neither a Renode log nor missing devices of QEMU", file=sys.stderr)
            return 2
        found += lacks
    new = 0
    for (where, what, bits), times in sorted(found.items()):
        known = where in args.known
        new += not known
        print(f"{'known  ' if known else 'MISSING'} {where}: {what}, {times} times"
              f"{f' [{bits}]' if bits else ''}")
    print(f"{new} not looked at" if new else "nothing missing that wasn't looked at")
    return 1 if new else 0


if __name__ == "__main__":
    sys.exit(main())
