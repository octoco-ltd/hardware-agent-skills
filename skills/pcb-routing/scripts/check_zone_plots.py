"""Compare saved KiCad 10 zone contours with positive X2 copper regions offline."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


def snapshot(board):
    layers = list(board.GetEnabledLayers().CuStack())
    if len(layers) != board.GetCopperLayerCount() or len(layers) < 2:
        raise ValueError("Incomplete copper stack")
    expected = [{"fills": Counter(), "zones": 0, "unfilled": 0, "disabled": 0} for _ in layers]
    for owner in [board, *board.GetFootprints()]:
        for zone in owner.Zones():
            if zone.GetIsRuleArea():
                continue
            for layer in zone.GetLayerSet().CuStack():
                row = expected[layers.index(layer)]
                row["zones"] += 1
                # The fill marker and saved polygons can disagree. Check both independently.
                if not zone.IsFilled():
                    row["disabled"] += 1
                if not zone.HasFilledPolysForLayer(layer):
                    row["unfilled"] += 1
                    continue
                polys = zone.GetFilledPolysList(layer)
                if not polys.OutlineCount() or polys.Area() <= 0:
                    row["unfilled"] += 1
                    continue
                for index in range(polys.OutlineCount()):
                    if polys.HoleCount(index):
                        raise ValueError("Unfractured polygon")
                    points = tuple((p.x, p.y) for p in polys.COutline(index).CPoints())
                    row["fills"][points] += 1
    return expected


def regions(text, number, total):
    """Strict KiCad default-origin 4.6 mm profile. Preserve vertex order and copies."""
    side = "Top" if number == 1 else "Bot" if number == total else "Inr"
    lines = text.splitlines()
    required = {
        "%TF.FileFunction,": f"%TF.FileFunction,Copper,L{number},{side}*%",
        "%TF.FilePolarity,": "%TF.FilePolarity,Positive*%",
        "%FS": "%FSLAX46Y46*%",
        "%MO": "%MOMM*%",
        "M02": "M02*",
    }
    for prefix, expected in required.items():
        if [s for s in lines if s.startswith(prefix)] != [expected]:
            raise ValueError("Missing or conflicting plot metadata")
    if lines[-1] != "M02*" or "%LPD*%" not in lines:
        raise ValueError("Incomplete Gerber")

    found = Counter()
    points = None
    copper = False
    for line in lines:
        if line.startswith(("%LPC", "%SR", "%OF", "%MI", "%IR", "%SF")):
            raise ValueError("Unsupported polarity or transform")
        if line == "G36*" and points is None:
            points = []
        elif line == "G37*" and points is not None:
            if len(set(points)) < 3 or points[0] != points[-1]:
                raise ValueError("Incomplete region")
            found[tuple(points[:-1])] += 1
            points = None
        elif points is not None:
            if line == "G01*":
                continue
            match = re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([12])\*", line)
            if not match or match[3] != ("1" if points else "2"):
                raise ValueError("Unsupported region path")
            # KiCad coordinates are nm, Gerber Y is inverted.
            points.append((int(match[1]), -int(match[2])))
        elif line.startswith(("G36", "G37")):
            raise ValueError("Unmatched region")
        elif re.fullmatch(r"X-?\d+Y-?\d+D0[13]\*", line):
            copper = True
    if points is not None or not (copper or found):
        raise ValueError("Unterminated or empty plot")
    return found


def compare(expected, directory, stem):
    rows = []
    for n, layer in enumerate(expected, 1):
        name = "F" if n == 1 else "B" if n == len(expected) else f"In{n - 1}"
        path = directory / f"{stem}-{name}_Cu.gbr"
        errors = []
        row = dict(layer=name + ".Cu", zones=layer["zones"], unfilled=layer["unfilled"],
                   saved_contours=layer["fills"].total(), errors=errors)
        rows.append(row)
        if layer["disabled"]:
            errors.append("missing_fill_marker")
        if layer["unfilled"]:
            errors.append("unfilled_zone")
        if not path.is_file() or path.is_symlink():
            errors.append("missing_or_unsafe_plot")
            continue
        data = path.read_bytes()
        row["plot_sha256"] = sha256(data).hexdigest()
        try:
            found = regions(data.decode("utf-8"), n, len(expected))
        except ValueError:
            errors.append("incomplete_or_unsupported_plot")
            continue
        row["regions"] = found.total()
        row["missing_contours"] = (layer["fills"] - found).total()
        if row["missing_contours"]:
            errors.append("saved_copper_missing")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("plots", type=Path)
    parser.add_argument("--expect-no-zones", action="store_true",
                        help="require zero native copper zones on a deliberately unzoned board")
    args = parser.parse_args()
    try:
        import pcbnew as k

        src = args.board
        if (not k.GetBuildVersion().startswith("10.") or src.suffix != ".kicad_pcb"
                or src.is_symlink() or not src.is_file() or not args.plots.is_dir()):
            raise ValueError("Expected KiCad 10, native board and plot directory")
        digest = sha256(src.read_bytes()).hexdigest()
        layers = snapshot(k.LoadBoard(str(src)))
        rows = compare(layers, args.plots, src.stem)
        if digest != sha256(src.read_bytes()).hexdigest():
            raise ValueError("Input changed")
    except (ImportError, AttributeError, RuntimeError, ValueError, OSError):
        print("Cannot inspect board or plots. Check KiCad 10 Python and inputs.", file=sys.stderr)
        return 2
    zones = sum(r["zones"] for r in rows)
    mismatch = bool(zones) == args.expect_no_zones
    print(json.dumps(dict(kicad=k.GetBuildVersion(), board_sha256=digest, zones=zones,
                          unexpected_zone_presence=mismatch, layers=rows), indent=2))
    return int(mismatch or any(r["errors"] for r in rows))


if __name__ == "__main__":
    sys.exit(main())
