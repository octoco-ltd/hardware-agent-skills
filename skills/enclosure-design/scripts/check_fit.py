"""Fail closed on missing assembly evidence. See ../FIT.md for the input contract."""

import argparse
import hashlib
import json
import math
from decimal import Decimal
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh
from shapely import Point, Polygon, box as rectangle
from shapely.ops import unary_union


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def number(n):
    if type(n) not in (float, int) or not math.isfinite(n):
        raise ValueError("Expected a finite number")
    return n


def positive(n):
    if number(n) <= 0:
        raise ValueError("Need a positive dimension or allowance")
    return n


def point(p):
    x, y = p
    return number(x), number(y)


def load_json(path):
    def unique(items):
        obj = dict(items)
        if len(items) != len(obj):
            raise ValueError("Duplicate keys")
        return obj

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def solid(path, offset):
    mesh = trimesh.load_mesh(path, file_type="stl")
    if not mesh.is_volume:
        raise ValueError("Provide a single closed rigid tray in mm")
    x, y, z = map(number, offset)
    body = md.Manifold(
        md.Mesh(np.array(mesh.vertices, dtype="f4"), np.array(mesh.faces, dtype="u4"))
    )
    if (
        body.status() != md.Error.NoError
        or body.is_empty()
        or len(body.decompose()) != 1
    ):
        raise ValueError("Invalid tray geometry")
    return body.translate([x, y, z])


def footprint(data, anchor, xy):
    x, y, side, angle, package = data["footprints"][anchor["ref"]]
    if [side, angle, package] != [
        anchor["side"],
        number(anchor["angle"]),
        anchor["package"],
    ]:
        raise ValueError(
            "Reconfirm footprint, face and orientation for " + anchor["ref"]
        )
    return xy([x, y])


def depth_check(item, origin, bottom, height, excursion, tray, outline):
    """Compare the registered dry guard with both the drawing and the placed model."""
    for field in ("mpn", "drawing", "mount_basis"):
        if not isinstance(item[field], str) or not item[field].strip():
            raise ValueError("Missing " + field + " for " + item["ref"])
    x, y = origin
    left, low, right, high = map(number, item["xy_box"])
    mount = number(item["mount"])
    if left >= right or low >= high or mount < 0:
        raise ValueError("Need a placed XY envelope and nonnegative mounting build")
    area = rectangle(x + left, y + low, x + right, y + high)
    if not area.intersection(outline).area > 0:
        raise ValueError("Installed envelope misses board for " + item["ref"])
    # Compare decimal drawing callouts before conversion to the geometry kernel.
    maximum = positive(item["height_max"])
    installed = Decimal(str(maximum)) + Decimal(str(mount))
    guard = Decimal(str(positive(item["guard_depth"])))
    model = item["model"]
    depth = None
    verified = False
    if model is not None:
        depth = positive(model["depth"])
        verified = (
            model["verified"] is True
            and model["mpn"] == item["mpn"]
            and isinstance(model["source"], str)
            and bool(model["source"].strip())
        )
    reach = positive(max(float(installed), float(guard), depth or 0))
    if item["side"] == "front":
        start, stop = bottom + height, bottom + height + excursion + reach
    elif item["side"] == "back":
        # In the absence of separate thickness and seat budgets, include all seat travel.
        start, stop = bottom - reach, bottom + excursion
    else:
        raise ValueError("Expected front or back")
    size = (right - left, high - low, stop - start)
    box = md.Manifold.cube(size).translate([x + left, y + low, start])
    overlap = box ^ tray
    if overlap.status() != md.Error.NoError or box.is_empty():
        raise ValueError("Invalid installed envelope")
    # Bound the distance search by the diagonal of both objects' joint bounds.
    a, b = (np.array(s.bounding_box()).reshape(2, 3) for s in (tray, box))
    limit = math.dist(np.minimum(a[0], b[0]), np.maximum(a[1], b[1]))
    gap = 0.0 if not overlap.is_empty() else number(box.min_gap(tray, limit))
    required = positive(item["clearance"])
    issues = []
    if installed > guard:
        issues.append("guard below installed maximum")
    if depth is not None and depth > float(guard):
        issues.append("model exceeds guard")
    if gap < required:
        issues.append("tray clearance")
    if not verified:
        issues.append("unverified or missing model")
    return {
        "check": "installed:" + item["ref"],
        "pass_check": not issues,
        "hold": not verified,
        "issues": issues,
        "mm": gap,
        "required_mm": required,
        "installed_max_mm": float(installed),
        "guard_margin_mm": float(guard - installed),
        "model_depth_mm": depth,
        "tested_z_mm": [start, stop],
    }


def checks(data, spec, tray, installed=()):
    if spec["schema"] != 1 or spec["units"] != "mm":
        raise ValueError("Use schema 1 in mm")
    origin = point(spec["pcb_origin"])

    def xy(p):
        x, y = point(p)
        return (x - origin[0], origin[1] - y)

    shape = Polygon([xy(v) for v in data["edge_mm"]])
    if not shape.is_valid or shape.area <= 0:
        raise ValueError("Invalid board outline")
    bottom = number(spec["pcb_bottom"])
    height = positive(data["thickness_mm"])
    excursion = number(spec["extra_height"])
    if excursion < 0:
        raise ValueError("Height uncertainty cannot shrink the board")
    z1 = bottom + height + excursion
    margin = positive(spec["edge_budget"])
    if not str(spec["basis"]).strip() or not isinstance(spec["basis"], str):
        raise ValueError("Supply the assembly and tolerance basis")
    # A cavity must surround the registered datum. A plate floating beside
    # the part could otherwise pass a zero-intersection test.
    aim = Point(point(spec["inside"]))
    if not shape.contains(aim):
        raise ValueError("Interior witness outside the board")

    # Project every obstruction across the occupied slab. Use a mid-plane
    # section for containment, including in a closed tube or a tapered case.
    def cavities(section):
        rings = [Polygon(r) for r in section.to_polygons()]
        candidates = [r for r in rings if r.is_valid and r.contains(aim)]
        if not candidates or len(candidates) % 2:
            raise ValueError("No enclosed empty pocket at witness")
        inner = min(candidates, key=lambda r: r.area)
        islands = [r for r in rings if r.within(inner) and not r.equals(inner)]
        return inner.difference(unary_union(islands))

    window = cavities(tray.slice((bottom + z1) / 2))
    # Ignore only the coincident support plane (10 nm in mm units).
    if height < 0.01:
        raise ValueError("Verify thickness units")
    band = tray.trim_by_plane([0, 0, 1], bottom + 0.00001).trim_by_plane(
        [0, 0, -1], -z1
    )
    if band.is_empty() or band.status() != md.Error.NoError:
        raise ValueError("No valid housing at PCB height")
    free = window.intersection(cavities(band.project()))
    outside = shape.difference(free).area
    gap = shape.distance(free.boundary) if free.covers(shape) else 0.0
    results = [
        {
            "check": "outline",
            "pass_check": gap >= margin,
            "mm": gap,
            "required_mm": margin,
            "outside_mm2": outside,
        }
    ]
    if not isinstance(spec["interfaces"], list):
        raise TypeError("Interfaces must be a list")
    explanation = spec.get("no_interfaces_reason")
    if not spec["interfaces"] and not (
        isinstance(explanation, str) and explanation.strip()
    ):
        raise ValueError("Explain why there are no interfaces")
    names = set()
    for a in spec["interfaces"]:
        label = a.get("id", a["ref"])
        if not isinstance(label, str) or not label.strip() or label in names:
            raise ValueError("Interface IDs must be nonempty and unique")
        names.add(label)
        d = math.dist(footprint(data, a, xy), point(a["target"]))
        worst = d + positive(a["error"])
        limit = positive(a["max_offset"])
        results.append(
            {
                "check": "registration:" + label,
                "pass_check": worst <= limit,
                "mm": worst,
                "max_mm": limit,
            }
        )
    if installed or "installed" in spec:
        parts = spec.get("installed")
        if not isinstance(parts, list) or not parts:
            raise ValueError("List the installed packages")
        seen = set()
        for part in parts:
            ref = part["ref"]
            if not isinstance(ref, str) or not ref.strip() or ref in seen:
                raise ValueError("Need distinct package references")
            seen.add(ref)
            part_origin = footprint(data, part, xy)
            results.append(
                depth_check(part, part_origin, bottom, height, excursion, tray, shape)
            )
        missing = set(installed) - seen
        if missing:
            raise ValueError(
                "Missing installed packages: " + ", ".join(sorted(missing))
            )
    radio = spec["antenna"]
    if radio is None:
        if (
            not isinstance(spec.get("no_radio_reason"), str)
            or not spec["no_radio_reason"].strip()
        ):
            raise ValueError("Explicit reason required for no antenna")
        return results

    # Conservative axis-aligned envelope distances, in assembly coordinates.
    def box(bounds):
        x, y, z, u, v, w = map(number, bounds)
        if x >= u or y >= v or z >= w:
            raise ValueError("Empty box")
        return (x, y, z, u, v, w)

    if not isinstance(radio["source"], str) or not radio["source"].strip():
        raise ValueError("Cite the module integration drawing")
    ax, ay = footprint(data, radio, xy)
    ref = (ax, ay, bottom) * 2
    zones = [tuple(a + b for a, b in zip(box(zone), ref)) for zone in radio["zones"]]
    limit = positive(radio["clearance"]) + positive(radio["uncertainty"])
    if not zones or not radio["obstacles"]:
        raise ValueError("Antenna zones and nearby metal inventory required")
    for name, obstacle in radio["obstacles"].items():
        b = box(obstacle)
        distance = min(
            math.hypot(*[max(0.0, z[i] - b[i + 3], b[i] - z[i + 3]) for i in range(3)])
            for z in zones
        )
        results.append(
            {
                "check": "antenna:" + name,
                "pass_check": distance >= limit,
                "mm": distance,
                "required_mm": limit,
            }
        )
    return results


def run(pcb, export, tray, manifest, installed=()):
    data, spec = load_json(export), load_json(manifest)
    hashes = {
        k: digest(p) for k, p in {"pcb": pcb, "export": export, "tray": tray}.items()
    }
    if data["pcb_sha256"] != hashes["pcb"] or spec["sha256"] != hashes:
        raise ValueError(
            "Stale board, footprint extract or housing. Review revisions and regenerate."
        )
    rows = checks(data, spec, solid(tray, spec["tray_translation"]), installed)
    status = "PASS" if all(c["pass_check"] for c in rows) else "FAIL"
    if any(c.get("hold") for c in rows):
        status = "HOLD"
    return {
        "scope": "registered geometry only",
        "sha256": hashes,
        "manifest": digest(manifest),
        "checks": rows,
        "status": status,
        "installed_refs": [p["ref"] for p in spec.get("installed", [])],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("pcb", "export", "tray", "manifest"):
        ap.add_argument(name, type=Path)
    ap.add_argument(
        "--installed",
        action="append",
        metavar="REF",
        default=[],
        help="require a mounted depth check for this reference (repeatable)",
    )
    args = ap.parse_args()
    try:
        report = run(**vars(args))
        print(json.dumps(report, allow_nan=False, indent=2))
        return {"PASS": 0, "FAIL": 1, "HOLD": 2}[report["status"]]
    except (
        KeyError,
        IndexError,
        TypeError,
        ValueError,
        OSError,
        RuntimeError,
        AttributeError,
        OverflowError,
    ) as exc:
        print(json.dumps({"status": "HOLD", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
