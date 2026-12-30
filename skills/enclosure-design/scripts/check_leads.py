"""Compare routed free lengths with the actual endpoints of a drawing dimension."""

import argparse
import itertools
import json
from math import dist, fsum, isfinite
from pathlib import Path

CASES = ("short", "nominal", "long")


def number(x):
    if type(x) not in (int, float) or not isfinite(x) or x < 0:
        raise ValueError("Expected a nonnegative finite measurement")
    return x


def point(x):
    if (
        not isinstance(x, list)
        or len(x) != 3
        or not all(type(v) in (int, float) and isfinite(v) for v in x)
    ):
        raise ValueError("Expected an XYZ point")
    return x


def review(data):
    if data["units"] != "mm" or any(
        not isinstance(data[k], str) or not data[k].strip()
        for k in ("drawing", "assembly", "source_datum")
    ):
        raise ValueError(
            "Specify mm, drawing revision/page, assembly revision and source datum"
        )
    length = number(data["length"])
    low = length - number(data["minus"])
    high = length + number(data["plus"])
    tol = number(data["numerical_error"])
    end = data["drawing_end"]
    if end == "wire_entry":
        if "body_projection" in data:
            raise ValueError(
                "Dimension ends at cable entry. Do not subtract the plug again"
            )
        targets = (low, length, high)
    elif end == "plug_tip":
        small, nominal, large = map(number, data["body_projection"])
        if not 0 < small <= nominal <= large:
            raise ValueError("Need min, nominal and max axial plug projection")
        targets = (low - large, length - nominal, high - small)
    else:
        raise ValueError(
            "Unknown dimension end. Resolve the drawing arrows before routing"
        )
    if targets[0] <= 0 or tol >= targets[0]:
        raise ValueError("Unusable free length or numerical tolerance")
    spacing = [b - a for a, b in itertools.pairwise(targets) if b > a]
    if spacing and 2 * tol >= min(spacing):
        raise ValueError("Numerical tolerance hides a length corner")
    leads = data["leads"]
    if not isinstance(leads, dict) or not leads:
        raise ValueError("List each conductor separately")
    rows = []
    for name, lead in leads.items():
        if not name.strip() or set(lead["routes"]) != set(CASES):
            raise ValueError("Need short, nominal and long routes per named conductor")
        start = point(lead["source"])
        entry = point(lead["entry"])
        if dist(start, entry) <= tol:
            raise ValueError("Indistinguishable lead datums")
        for case, target in zip(CASES, targets):
            pts = [point(p) for p in lead["routes"][case]]
            if len(pts) < 2:
                raise ValueError("Empty route")
            measured = fsum(dist(a, b) for a, b in itertools.pairwise(pts))
            endpoint = max(dist(start, pts[0]), dist(entry, pts[-1]))
            error = measured - target
            rows.append(
                {
                    "lead": name,
                    "case": case,
                    "free_mm": target,
                    "arc_mm": measured,
                    "excess_mm": error,
                    "endpoint_error_mm": endpoint,
                    "passes": max(abs(error), endpoint) <= tol,
                }
            )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8"))
        rows = review(data)
    except (KeyError, ValueError, TypeError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    print(
        json.dumps(
            {
                "assembly": data["assembly"],
                "drawing": data["drawing"],
                "scope": "centreline length and endpoints only",
                "routes": rows,
            },
            indent=2,
        )
    )
    return 0 if all(r["passes"] for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
