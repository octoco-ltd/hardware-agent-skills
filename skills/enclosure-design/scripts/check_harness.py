"""Screen sampled 3D wire centrelines across independent length cases."""

import argparse
import json
import math
from bisect import bisect_right
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
        raise ValueError("Expected a finite nonnegative dimension in mm")
    return value


def named(mapping):
    if (
        not isinstance(mapping, dict)
        or not mapping
        or not all(isinstance(name, str) and name.strip() for name in mapping)
    ):
        raise ValueError("Supply a nonempty object with distinct, named entries")
    return sorted(mapping)


def family(lead, worst_only):
    if set(lead) - {"diameter_mm", "motion_mm", "step_mm", "routes"}:
        raise ValueError("Unexpected lead field")
    diameter = number(lead["diameter_mm"])
    motion = number(lead.get("motion_mm", 0))
    if not diameter:
        raise ValueError("Supply the maximum insulated diameter")
    routes = lead["routes"]
    names = named(routes)
    points = []
    steps = []
    for name in names:
        raw = routes[name]
        if isinstance(raw, list) and any(
            not isinstance(p, list) or any(type(v) not in (int, float) for v in p)
            for p in raw
        ):
            raise ValueError("Supply numeric XYZ coordinates")
        xyz = np.asarray(raw)
        if (
            xyz.ndim != 2
            or xyz.shape[1] != 3
            or len(xyz) < 2
            or xyz.dtype.kind not in "fiu"
            or not np.isfinite(xyz).all()
        ):
            raise ValueError("Need at least two finite XYZ points per route")
        xyz = xyz.astype(float, copy=False)
        chord = float(np.linalg.norm(np.diff(xyz, axis=0), axis=1).max())
        if not math.isfinite(chord) or not chord:
            raise ValueError("Degenerate route")
        step = number(lead.get("step_mm", chord))
        if step < chord and not math.isclose(step, chord, rel_tol=1e-12):
            raise ValueError("Arc step bound smaller than a sampled chord")
        steps.append(max(step, chord))
        points.append(xyz)

    # Joining samples never creates segments between different length cases.
    if worst_only:
        starts = np.cumsum([0] + [len(p) for p in points[:-1]]).tolist()
        return [
            (names, starts, cKDTree(np.vstack(points)), max(steps), diameter, motion)
        ]
    return [
        ([name], [0], cKDTree(p), step, diameter, motion)
        for name, p, step in zip(names, points, steps)
    ]


def review(data, worst_only=False):
    if (
        set(data) != {"units", "assembly", "clearance_mm", "leads"}
        or data["units"] != "mm"
        or not isinstance(data["assembly"], str)
        or not data["assembly"].strip()
    ):
        raise ValueError("Supply units mm, assembly revision, clearance_mm and leads")
    gap = number(data["clearance_mm"])
    leads = data["leads"]
    names = named(leads)
    if len(names) < 2:
        raise ValueError("Need at least two independent wires")
    groups = {name: family(leads[name], worst_only) for name in names}
    rows = []
    for a, b in combinations(names, 2):
        for left, right in product(groups[a], groups[b]):
            ca, sa, ta, ha, da, ma = left
            cb, sb, tb, hb, db, mb = right
            # A subset minimum is an upper bound. Prune distant tree branches
            # on dense families without excluding ties or skipping any sample.
            bound = math.inf
            if len(ta.data) > 128:
                pilot, _ = tb.query(ta.data[:: math.ceil(len(ta.data) / 128)])
                bound = math.nextafter(float(pilot.min()) + 1e-6, math.inf)
            distances, nearest = tb.query(ta.data, distance_upper_bound=bound)
            i = int(distances.argmin())
            j = int(nearest[i])
            d = float(distances[i])
            if not math.isfinite(d):
                raise ValueError("Distance overflow")
            ia, ib = bisect_right(sa, i) - 1, bisect_right(sb, j) - 1
            radii = [da / 2, db / 2]
            allowances = [*radii, ha / 2, hb / 2, ma, mb]
            margin = d - math.fsum([*allowances, gap])
            rows.append(
                {
                    "leads": [a, b],
                    "cases": [ca[ia], cb[ib]],
                    "indices": [i - sa[ia], j - sb[ib]],
                    "case_pairs": len(ca) * len(cb),
                    "distance_mm": d,
                    "step_mm": [ha, hb],
                    "diameter_mm": [da, db],
                    "motion_mm": [ma, mb],
                    "sample_gap_mm": d - math.fsum(radii),
                    "gap_lower_bound_mm": d - math.fsum(allowances),
                    "clearance_mm": gap,
                    "margin_mm": margin,
                    "passes": margin > 0,
                }
            )
    return rows


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument(
        "--worst-only",
        action="store_true",
        help="Combine each wire's samples using its largest step",
    )
    args = parser.parse_args()
    try:
        data = json.loads(
            args.file.read_text(encoding="utf-8"), object_pairs_hook=unique
        )
        rows = review(data, args.worst_only)
    except (KeyError, ValueError, TypeError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    print(
        json.dumps(
            {
                "assembly": data["assembly"],
                "scope": "sampled wire pairs with supplied displacement bounds only",
                "clearance_mm": data["clearance_mm"],
                "worst_only": args.worst_only,
                "pairs": rows,
            },
            indent=2,
        )
    )
    return 0 if all(row["passes"] for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
