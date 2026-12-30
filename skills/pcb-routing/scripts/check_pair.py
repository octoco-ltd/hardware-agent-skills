"""Screen same-layer parallel spans on two explicit nets, independent of name inference."""

import argparse
import hashlib
import json
import math
from pathlib import Path

EPS = 1e-8  # numerical roundoff in mm, not an allowance for fabrication


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def intervals(a, others, low, high):
    """Project qualifying straight runs onto a, taking the union to avoid double counting."""
    layer, x, y, u, v, width = a
    dx, dy = u - x, v - y
    length = math.hypot(dx, dy)
    spans = []
    for plane, p, q, r, s, w in others:
        if layer != plane or abs(dx * (s - q) - dy * (r - p)) > EPS * length:
            continue
        gap = abs(dx * (q - y) - dy * (p - x)) / length - (width + w) / 2
        if not low - EPS <= gap <= high + EPS:
            continue
        begin, end = sorted(
            (
                (dx * (p - x) + dy * (q - y)) / length,
                (dx * (r - x) + dy * (s - y)) / length,
            )
        )
        if end > 0 and begin < length:
            spans.append((max(0, begin), min(length, end)))
    total = last = 0
    for start, end in sorted(spans):
        total += max(0, end - max(start, last))
        last = max(last, end)
    return length, total


def compare(runs, vias, width, gap_min, gap_max, max_outside=None, max_skew=None):
    if len(runs) != 2 or set(runs) != set(vias) or not all(runs):
        raise ValueError("Specify two different named nets")
    if (
        not all(finite(v) and v > 0 for v in (gap_min, gap_max, width))
        or gap_min > gap_max
    ):
        raise ValueError(
            "Width and minimum/maximum edge gaps must be positive and ordered"
        )
    if any(v is not None and (not finite(v) or v < 0) for v in (max_outside, max_skew)):
        raise ValueError("Invalid limit")
    for name, segments in runs.items():
        if not segments or type(vias[name]) != int or vias[name] < 0:
            raise ValueError(
                f"No usable straight copper or invalid via count on {name}"
            )
        for layer, x, y, u, v, w in segments:
            if (
                not layer
                or not all(finite(t) for t in (x, y, u, v, w))
                or math.hypot(x - u, y - v) < EPS
                or w <= 0
            ):
                raise ValueError(f"Invalid segment on {name}")
    result = {}
    issues = []
    for name, segments in runs.items():
        partner = next(other for other in runs if other != name)
        length = parallel = 0
        for piece in segments:
            full, span = intervals(piece, runs[partner], gap_min, gap_max)
            length += full
            parallel += span
        if any(abs(item[-1] - width) > EPS for item in segments):
            issues.append(f"{name} width differs from profile")
        if max_outside is not None and length - parallel > max_outside + EPS:
            issues.append(f"{name} outside corridor")
        result[name] = {
            "planar_mm": round(length, 6),
            "parallel_mm": round(parallel, 6),
            "parallel_percent": round(100 * parallel / length, 3),
            "outside_mm": round(length - parallel, 6),
            "via_count": vias[name],
            "widths_mm": sorted({row[-1] for row in segments}),
        }
    lengths = [
        math.fsum(math.hypot(u - x, v - y) for _, x, y, u, v, _ in chain)
        for chain in runs.values()
    ]
    delta = abs(lengths[0] - lengths[1])
    if max_skew is not None and delta > max_skew + EPS:
        issues.append("Planar length difference above limit")
    if len(set(vias.values())) > 1:
        issues.append("Unequal via counts. Check layer transitions and barrel lengths")
    if None in (max_outside, max_skew):
        issues.append("Incomplete limits. Diagnostic comparison only")
    return {
        "nets": result,
        "planar_delta_mm": round(delta, 6),
        "width_mm": width,
        "edge_gap_mm": [gap_min, gap_max],
        "max_outside_mm": max_outside,
        "max_planar_delta_mm": max_skew,
        "review": issues,
    }


def extract(board, names):
    runs = {name: [] for name in names}
    vias = dict.fromkeys(names, 0)
    for item in board.GetTracks():
        name = item.GetNetname()
        if name not in runs:
            continue
        if item.GetClass() == "PCB_VIA":
            vias[name] += 1
        elif item.GetClass() == "PCB_TRACK":
            a, b = item.GetStart(), item.GetEnd()
            runs[name].append(
                (
                    board.GetLayerName(item.GetLayer()),
                    *(n / 1e6 for n in (a.x, a.y, b.x, b.y, item.GetWidth())),
                )
            )
        else:
            raise ValueError(f"Unsupported track type {item.GetClass()} on {name}")
    return runs, vias


def main():
    import pcbnew as k

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("names", nargs=2)
    for key in ("width", "gap-min", "gap-max", "max-outside", "max-skew"):
        parser.add_argument("--" + key, type=float, required=not key.startswith("max-"))
    args = parser.parse_args()
    digest = hashlib.sha256(args.board.read_bytes()).hexdigest()
    report = compare(
        *extract(k.LoadBoard(str(args.board)), args.names),
        args.width,
        args.gap_min,
        args.gap_max,
        args.max_outside,
        args.max_skew,
    )
    if digest != hashlib.sha256(args.board.read_bytes()).hexdigest():
        raise ValueError("Board changed during inspection")
    report.update(pcb_sha256=digest, kicad=k.GetBuildVersion())
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    return int(bool(report["review"]))


if __name__ == "__main__":
    raise SystemExit(main())
