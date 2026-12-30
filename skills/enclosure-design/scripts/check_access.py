"""Screen same-side package and test-access envelopes on a saved KiCad 10 board."""

import argparse
import hashlib
import json
import math
from pathlib import Path


def extract(board, k):
    """Conservatively enclose pads, fab outlines and courtyards in board coordinates."""
    for fp in board.GetFootprints():
        side = "back" if fp.IsFlipped() else "front"
        ref = fp.GetReference()
        layers = (k.B_Fab, k.B_CrtYd) if fp.IsFlipped() else (k.F_Fab, k.F_CrtYd)
        items = [
            *fp.Pads(),
            *(
                g
                for g in fp.GraphicalItems()
                if g.GetLayer() in layers and g.GetClass() == "PCB_SHAPE"
            ),
        ]
        bounds = [item.GetBoundingBox() for item in items]
        if not bounds:
            raise ValueError(f"No pad or outline for {ref}. Inspect manually.")
        yield (
            ref,
            side,
            (
                min(b.GetLeft() for b in bounds) / 1e6,
                min(b.GetTop() for b in bounds) / 1e6,
                max(b.GetRight() for b in bounds) / 1e6,
                max(b.GetBottom() for b in bounds) / 1e6,
            ),
        )


def review(parts, focus, minimum):
    if type(minimum) not in (float, int) or not math.isfinite(minimum) or minimum < 0:
        raise ValueError("Expected a nonnegative finite minimum edge gap in mm")
    packages = {}
    for ref, side, rect in parts:
        if not ref or ref in packages or side not in ("front", "back"):
            raise ValueError(f"Ambiguous placement {ref}")
        x0, y0, x1, y1 = rect
        if not all(math.isfinite(v) for v in rect) or x1 <= x0 or y1 <= y0:
            raise ValueError(f"Invalid bounds for {ref}")
        packages[ref] = side, rect
    if not focus or set(focus) - packages.keys():
        raise ValueError("Specify existing references to check")
    findings, nearest = [], {}
    for ref in sorted(set(focus)):
        side, (l1, t1, r1, b1) = packages[ref]
        distances = []
        for other, (face, (l2, t2, r2, b2)) in packages.items():
            if side != face or ref == other:
                continue
            dx, dy = max(l1 - r2, l2 - r1), max(t1 - b2, t2 - b1)
            gap = math.hypot(max(0, dx), max(0, dy))
            distances.append((gap, other))
            if max(dx, dy) <= 0 or gap + 1e-9 < minimum:
                findings.append(
                    {
                        "reference": ref,
                        "neighbour": other,
                        "side": side,
                        "gap_mm": round(gap, 7),
                        "touch_or_overlap": max(dx, dy) <= 0,
                    }
                )
        if not distances:
            raise ValueError(f"No same-side comparison for {ref}")
        gap, other = min(distances)
        nearest[ref] = {"gap_mm": round(gap, 7), "neighbour": other, "side": side}
    return {"minimum_mm": minimum, "nearest": nearest, "review": findings}


def main():
    import pcbnew as k

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("--ref", action="append", required=True)
    parser.add_argument("--minimum-mm", type=float, required=True)
    args = parser.parse_args()
    digest = hashlib.sha256(args.board.read_bytes()).hexdigest()
    result = review(extract(k.LoadBoard(str(args.board)), k), args.ref, args.minimum_mm)
    if digest != hashlib.sha256(args.board.read_bytes()).hexdigest():
        raise ValueError("Input changed during inspection")
    result.update(pcb_sha256=digest, kicad=k.GetBuildVersion())
    print(json.dumps(result, indent=2, allow_nan=False, sort_keys=True))
    return int(bool(result["review"]))


if __name__ == "__main__":
    raise SystemExit(main())
