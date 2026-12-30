"""Compare a KiCad 10 board with machine-only BOM and placement CSV references."""

import argparse
import csv
import hashlib
import json
from itertools import combinations
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reference(text):
    ref = text.strip()
    require(
        ref and not any(c.isspace() or c in ",;?*" for c in ref),
        f"Need one annotated reference, got {text!r}",
    )
    return ref


def inventory(board):
    require(
        len(board.GetVariantNamesForUI()) == 1 and not board.GetCurrentVariant(),
        "Resolve named variants to a single reviewed board first",
    )
    groups = dict(machine=set(), hand=set(), dnp=set(), excluded=set())
    seen = set()
    for part in board.GetFootprints():
        ref = reference(part.GetReference())
        require(ref not in seen, "Duplicate board reference " + ref)
        seen.add(ref)
        if part.IsDNP():
            group = "dnp"
        elif part.IsExcludedFromPosFiles():
            group = "excluded" if part.IsExcludedFromBOM() else "hand"
        else:
            require(
                not part.IsExcludedFromBOM(),
                "Included in placement but excluded from BOM at " + ref,
            )
            group = "machine"
        groups[group].add(ref)
    require(groups["machine"], "No machine population on this board")
    return groups


def read_csv(path, grouped):
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f, strict=True)
        fields = [v.strip().lower() for v in next(rows, [])]
        require(len(set(fields)) == len(fields), "Duplicate header")
        refs = [i for i, v in enumerate(fields) if v in ("designator", "reference", "ref")]
        qty = [i for i, v in enumerate(fields) if v in ("quantity", "qty")]
        require(len(refs) == 1 and len(qty) <= 1, "Check reference and quantity headers")
        for row in rows:
            if not row:
                continue
            where = f"{path.name} row {rows.line_num}"
            require(len(row) == len(fields), "Wrong column count in " + where)
            values = row[refs[0]].split(",")
            require(grouped or len(values) == 1, "Grouped placement in " + where)
            if qty:
                require(
                    row[qty[0]].strip() == str(len(values)), "Quantity mismatch in " + where
                )
            for value in values:
                ref = reference(value)
                require(ref not in seen, f"Repeated {ref} in {where}")
                seen.add(ref)
    return seen


def compare(groups, bom, cpl):
    expected = groups["machine"]
    return {
        "status": "PASS" if expected == bom == cpl else "REVIEW",
        "board": {key: sorted(refs) for key, refs in groups.items()},
        "missing_both": sorted(expected - (bom | cpl)),
        "missing_bom": sorted(expected - bom),
        "missing_cpl": sorted(expected - cpl),
        "extra_bom": sorted(bom - expected),
        "extra_cpl": sorted(cpl - expected),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "bom", "cpl"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()

    def digests():
        return {n: hashlib.sha256(p.read_bytes()).hexdigest() for n, p in vars(args).items()}

    try:
        import pcbnew

        require(
            not any(a.samefile(b) for a, b in combinations(vars(args).values(), 2)),
            "Use three distinct files",
        )
        hashes = digests()
        board = pcbnew.LoadBoard(str(args.board))
        result = compare(inventory(board), read_csv(args.bom, True), read_csv(args.cpl, False))
        require(hashes == digests(), "Inputs changed during check")
        print(json.dumps(dict(result, sha256=hashes), indent=2))
        return int(result["status"] != "PASS")
    except (
        ImportError,
        OSError,
        RuntimeError,
        ValueError,
        AttributeError,
        csv.Error,
    ) as error:
        print(json.dumps({"status": "HOLD", "error": str(error)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
