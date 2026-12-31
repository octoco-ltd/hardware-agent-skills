"""Check that every register value in a driver names the page it comes from, and that the page says so.

    python3 sources.py sources.json driver.c [more files]

A tag in a comment names a document, a page as the PDF viewer counts it, and words from that page:

    #define CTRL1       0x20   /* [DS p.37 "CTRL1 20h"] */
    /* [DS p.37 "0101 100 Hz" "Low-power mode 4"] covers the lines below it up to an empty line */
    #define ODR_100_HZ  0x50

    [own: reason]      a value that you chose, such as a buffer size
    [open: question]   a value that nobody has found in a document yet

sources.json gives the documents. The PDF is read with pdftotext (Poppler). Quote
only words that stand together, and a table cell that is broken over two lines in its parts:
"TIM2_" "CH2". Values from two places are two quotes.

    {"DS": {"document": "ACME123 datasheet", "revision": "Rev 4, May 2025", "pdf": "docs/acme123.pdf"}}

A document that you read somewhere else, such as SheetsData, says where instead of "pdf":
"read": "SheetsData, 31 December 2026". Its pages are counted apart, because this script can't open them.

The script finds hexadecimal and binary numbers, shifts, and other numbers above 1 that a register, a
constant or a device tree property is given. It doesn't see a number passed to a function, such as a pin's alternate function,
the bits that a maker's header names, an enum, a field of a C initialiser (.speed = 400000) or a
decimal table over several lines. It can't tell whether the words support the value: a person
or a second reader compares the two. Run it on drivers and board setup, not on the application.

Exit code 0: every value has a source, and every page it could open holds the quoted words. 1: something is open.
2: a file can't be used.
"""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

TEXT = r'(?P<text>"(?:\\.|[^"\\\n])*")'  # a string, so that "//" in one starts no comment
C_LIKE = re.compile(TEXT + r"|/\*.*?\*/|//[^\n]*", re.S)
HASH = re.compile(TEXT + r"|#[^\n]*")  # Python, shell, YAML
TAG = re.compile(r'\[(?:(own|open): *([^\]]+)|(\w+) p\. ?(\d+)((?: *"[^"]+")+))\]')
NUMBER = r"(?<![\w.])(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+)\w*"
PLAIN = r"(?<![\w.])\d[\d_]*(?:\.\d*)?\w*"
# A hexadecimal or binary number, 1 << 5, or 6U << TIM_CCMR1_OC1M_Pos.
VALUE = re.compile(rf"{NUMBER}|<<\s*\(?\s*\d+|{PLAIN}\s*<<\s*\(?\s*[A-Z_]")
REGISTER = re.compile(r"(?:->|\.)\s*[A-Z]\w*(?:\[[^\]]*\])?\s*[|&^+-]?=(?!=)(?P<given>[^;]*)")
DEFINITION = re.compile(
    r"^\s*(?:#\s*define\s+\w+(?:\([^)]*\))?|(?:pub |static )*const\b[^=]*=|\w+\s*=(?!=))"
    r"(?P<given>[^\n;]*)"
)
LIKE_TAG = re.compile(r"\[(?:own|open)\b|\[\w+ p\.")
PROPERTY = re.compile(r"(?:^|[{;])\s*(?!#)[\w,.-]+\s*=\s*(?:\[(?P<bytes>[^\]]*)|(?P<given><.*))")  # device tree
IGNORED = re.compile(r"\(\s*[a-z]\w*\s*\)|\bsizeof\b|(?<![\w)])\.[\w.]+(?=\s*=)")  # casts, .field =


class InputError(Exception):
    """A file gives no answer; the message says why."""


def words(text):
    return re.findall(r"[^\W_]+(?:[.,_/+-][^\W_]+)*", text.lower())


def stands(quote, text):
    """Whether the quote is there in one piece, whatever the spacing: "5ms" isn't in "7.5ms"."""
    letters = r"\s*".join(map(re.escape, re.sub(r"\s+", "", quote)))
    return bool(re.search(rf"(?<![\w.]){letters}(?!\w|\.\d)", text, re.I))


class Documents:
    def __init__(self, path):
        self.folder = path.parent
        self.listed = json.loads(path.read_text(encoding="utf-8"))
        for key, entry in self.listed.items():
            if not all(entry.get(field) for field in ("document", "revision")):
                raise InputError(f"{key}: needs a document and its revision")
        self.pages = {}

    def elsewhere(self, key):
        """Whether the document was read somewhere else, so that its pages can't be opened here."""
        entry = self.listed.get(key, {})
        return bool(entry.get("read")) and not entry.get("pdf")

    def page(self, key, number):
        """The text of one page, or None if the PDF isn't here."""
        pdf = self.folder / self.listed[key].get("pdf", "")
        if not pdf.is_file():
            return None
        if (key, number) not in self.pages:
            # A table reads right by its rows, text in columns by its flow.
            self.pages[key, number] = "\n\f\n".join(
                subprocess.run(
                    ["pdftotext", *way, "-f", str(number), "-l", str(number), str(pdf), "-"],
                    capture_output=True, stdin=subprocess.DEVNULL, timeout=60,
                ).stdout.decode(errors="replace")
                for way in (["-layout"], [])
            )
        return self.pages[key, number]

    def fault(self, key, number, quotes):
        """What is wrong with this source, or None."""
        if key not in self.listed:
            return f"{key} is not in the list of documents"
        text = self.page(key, number)
        if text is None:
            return f"the PDF of {key} isn't here, so nobody checked p. {number}"
        if not text.strip():
            return f"{key} p. {number} holds no text: look at the page"
        there = set(words(text))
        for quote in quotes:
            if len(re.sub(r"[\W_]", "", quote)) < 3:
                return f'"{quote}" is too short to prove anything'
            if stands(quote, text):
                continue
            if gone := set(words(quote)) - there:
                return f'{key} p. {number} doesn\'t say "{quote}" (missing: {", ".join(sorted(gone))})'
            return f'{key} p. {number} has the words of "{quote}", but not together'
        return None


def above_one(text):
    return any(re.sub(r"\D", "", number) not in {"0", "1"} for number in re.findall(PLAIN, text))


def gives_value(line, tree=False):
    """Whether the line gives a number to a register or a name, and isn't arithmetic on variables."""
    if tree:
        match = PROPERTY.search(line)
        return bool(match) and (match["bytes"] is not None or bool(re.search(NUMBER, line)) or above_one(match["given"]))
    if VALUE.search(line):
        return True
    match = REGISTER.search(line) or DEFINITION.search(line)
    if not match:
        return False
    given = IGNORED.sub(" ", match["given"])
    others = re.sub(PLAIN, " ", given)
    if re.search(r"(?<!\w)[a-z]\w*", others):
        return False
    return above_one(given)


def blank(match):
    return re.sub(r"[^\n]", " ", match[0])


def read(path):
    """For each line: its code without comments and strings, and the tags that start on it. A tag
    that can't be read is None."""
    text = path.read_text(encoding="utf-8", errors="replace")
    tags = {}
    pattern = HASH if path.suffix in {".py", ".sh", ".yaml", ".yml"} else C_LIKE
    for comment in pattern.finditer(text):
        said = "" if comment["text"] else comment[0]
        good = {tag.start(): tag for tag in TAG.finditer(said)}
        for start in sorted(good.keys() | {like.start() for like in LIKE_TAG.finditer(said)}):
            line = text.count("\n", 0, comment.start() + start)
            tags.setdefault(line, []).append(good.get(start))
    return text.splitlines(), pattern.sub(blank, text).splitlines(), tags


def check(path, documents):
    """(problems, number of values, sources looked up, sources read elsewhere)."""
    raw, code, tags = read(path)
    problems, values, checked, elsewhere, covered = [], 0, 0, 0, False
    for number, line in enumerate(raw):
        if not line.strip():
            covered = False
        for tag in tags.get(number, []):
            if tag is None:
                problems.append((number, "this source can't be read: see how one is written"))
                continue
            covered = True
            if tag[1] == "open":
                problems.append((number, f"open: {tag[2].strip()}"))
            elif tag[3] and documents.elsewhere(tag[3]):
                elsewhere += 1
            elif tag[3]:
                checked += 1
                if fault := documents.fault(tag[3], int(tag[4]), re.findall(r'"([^"]+)"', tag[5])):
                    problems.append((number, fault))
        text = code[number] if number < len(code) else ""
        if gives_value(text, tree=path.suffix in {".dts", ".dtsi", ".overlay"}):
            values += 1
            if not covered:
                problems.append((number, f"no source: {text.strip()}"))
    return problems, values, checked, elsewhere


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("documents", type=Path)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    found = total = sources = trusted = 0
    try:
        documents = Documents(args.documents)
        for path in args.files:
            problems, values, checked, elsewhere = check(path, documents)
            found, total = found + len(problems), total + values
            sources, trusted = sources + checked, trusted + elsewhere
            for number, problem in problems:
                print(f"{path}:{number + 1}: {problem}")
            if not values:
                print(f"{path}: no value found")
    except (InputError, OSError, ValueError, AttributeError, subprocess.SubprocessError) as error:
        print(f"no result: {error}", file=sys.stderr)
        return 2
    if not total:
        print("no result: no register value found", file=sys.stderr)
        return 2
    read = f"{trusted} read elsewhere and not looked up, " if trusted else ""
    print(f"{total} lines with values, {sources} sources looked up, {read}{found} open")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
