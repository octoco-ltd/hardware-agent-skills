"""Check straight jumper fit between two registered, parallel KiCad 10 boards."""

import argparse
import hashlib
import json
import math
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(n):
    require(type(n) in (int, float) and math.isfinite(n), "Need a finite dimension")
    return n


def point(pair):
    x, y = pair
    return number(x), number(y)


def place(xy, spec):
    x, y = xy
    a, b = point(spec["origin"])
    u, v = point(spec["offset"])
    angle, flip = number(spec["rotation"]), spec["mirror_x"]
    require(angle in (0, 90, 180, 270) and type(flip) is bool, "Invalid transform")
    x, y = x - a, b - y
    if flip:
        x = -x
    for _ in range(int(angle // 90)):
        x, y = -y, x
    return x + u, y + v


def pad_data(k, board, endpoint):
    require(isinstance(endpoint, list), "Use [reference, pad, net]")
    ref, pin, net = endpoint
    require(
        all(isinstance(n, str) and n.strip() for n in (ref, pin, net)), "Missing pin identity"
    )
    parts = [fp for fp in board.GetFootprints() if fp.GetReference() == ref]
    require(len(parts) == 1, "Missing or duplicate reference " + ref)
    pads = [p for p in parts[0].Pads() if p.GetNumber() == pin]
    label = f"{ref}.{pin}"
    require(len(pads) == 1, "Missing or duplicate pad " + label)
    pad = pads[0]
    require(
        pad.GetNetname() == net and not net.startswith("unconnected-"),
        "Unexpected net at " + label,
    )
    drill = pad.GetDrillSize()
    require(
        pad.GetAttribute() == k.PAD_ATTRIB_PTH
        and pad.GetDrillShape() == k.PAD_DRILL_SHAPE_CIRCLE
        and drill.x == drill.y > 0
        and not pad.GetPrimaryDrillCappedFlag()
        and not pad.GetPrimaryDrillFilledFlag()
        and (pad.GetPrimaryDrillStartLayer(), pad.GetPrimaryDrillEndLayer())
        == (k.F_Cu, k.B_Cu)
        and not any(pad.GetSecondaryDrillSize())
        and not any(pad.GetTertiaryDrillSize()),
        "Need a circular plated through hole at " + label,
    )
    layers = pad.GetLayerSet()
    for layer, mask, paste in ((k.F_Cu, k.F_Mask, k.F_Paste), (k.B_Cu, k.B_Mask, k.B_Paste)):
        size = pad.GetSize(layer)
        require(
            layers.Contains(mask)
            and not layers.Contains(paste)
            and pad.FlashLayer(layer)
            and pad.GetShape(layer) == k.PAD_SHAPE_CIRCLE
            and not any(pad.GetOffset(layer))
            and size.x == size.y > drill.x
            and size.x + 2 * pad.GetSolderMaskExpansion(layer) > drill.x,
            "Check concentric lands, mask and paste at " + label,
        )
    return [k.ToMM(v) for v in pad.GetPosition()], k.ToMM(drill.x)


def fit(bores, thickness, spec):
    """Worst radial spare for a plumb rod or a line through measured midplanes."""
    wire, gap, reserve, move, tilt = (
        number(spec[key])
        for key in ("wire_max", "gap_min", "radial_reserve", "assembly_error", "max_tilt_deg")
    )
    require(
        min(wire, gap) > 0 and min(reserve, move, tilt) >= 0 and tilt < 90,
        "Invalid fit budget",
    )
    radii = []
    span = gap
    thick = []
    for side, hole, t in zip(("upper", "lower"), bores, thickness, strict=True):
        b = spec[side]
        shrink, err, delta = (
            number(b[key]) for key in ("bore_minus", "position_error", "extra_thickness")
        )
        require(
            min(shrink, err, delta) >= 0 and number(hole) > shrink and number(t) > delta,
            "Invalid " + side + " limits",
        )
        radii.append((hole - shrink) / 2)
        span += (t - delta) / 2
        thick.append(t + delta)
        move += err
    # The optimal plumb axis belongs to both discs eroded by the wire radius.
    r, s = radii
    plumb = min(r, s, (r + s - move) / 2) - wire / 2 - reserve
    slope = move / span
    angle = math.degrees(math.atan(slope))
    # Inclined circular wire has an elliptical section, displaced at each face.
    lean = (
        min(rad - t * slope / 2 for rad, t in zip(radii, thick))
        - wire / 2 * math.hypot(1, slope)
        - reserve
    )
    return {
        "min_bores_mm": [2 * r, 2 * s],
        "max_mismatch_mm": move,
        "plumb_margin_mm": plumb,
        "centred_tilt_deg": angle,
        "tilted_margin_mm": lean,
        "pass_check": plumb > 1e-9 or (tilt > 0 and angle <= tilt and lean > 1e-9),
    }


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON keys")
    return result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(k, upper, lower, manifest):
    raw = manifest.read_bytes()
    spec = json.loads(raw, object_pairs_hook=unique)
    require(
        spec["units"] == "mm" and isinstance(spec["source"], str) and spec["source"].strip(),
        "Supply wire, fabrication and fixture evidence in mm",
    )
    require(isinstance(spec["links"], list) and spec["links"], "No links")
    boards = {}
    thickness = []
    for side, path in (("upper", upper), ("lower", lower)):
        expected = spec[side]["sha256"]
        require(digest(path) == expected, "Stale " + side + " board")
        board = k.LoadBoard(str(path))
        require(board and digest(path) == expected, "Unable to verify " + side + " board")
        boards[side] = board
        thickness.append(k.ToMM(board.GetDesignSettings().GetBoardThickness()))
    seen = set()
    mapping = {}
    rows = []
    for pair in spec["links"]:
        target = point(pair["target"])
        require(target not in seen, "Duplicate target")
        seen.add(target)
        bores = []
        for side, board in boards.items():
            endpoint = pair[side]
            key = (side, *endpoint[:2])
            require(key not in seen, "Repeated pad")
            seen.add(key)
            xy, d = pad_data(k, board, endpoint)
            require(
                math.dist(place(xy, spec[side]), target) < 1e-6,
                "Check " + side + " datum or target at " + endpoint[0],
            )
            bores.append(d)
        a, b = pair["upper"][2], pair["lower"][2]
        require(
            mapping.setdefault(("upper", a), b) == b
            and mapping.setdefault(("lower", b), a) == a,
            "Link set joins distinct nets on one board",
        )
        rows.append(
            {
                "upper": pair["upper"],
                "lower": pair["lower"],
                "target": target,
                **fit(bores, thickness, spec),
            }
        )
    return {
        "kicad": k.GetBuildVersion(),
        "sha256": {s: spec[s]["sha256"] for s in boards},
        "manifest": hashlib.sha256(raw).hexdigest(),
        "thickness_mm": thickness,
        "links": rows,
        "status": "PASS" if all(r["pass_check"] for r in rows) else "REVIEW",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("upper", "lower", "manifest"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    try:
        import pcbnew as k

        report = check(k, **vars(args))
        print(json.dumps(report, indent=2, allow_nan=False))
        return int(report["status"] != "PASS")
    except (
        ImportError,
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        RuntimeError,
        OSError,
        OverflowError,
        AttributeError,
    ) as exc:
        print(json.dumps({"status": "HOLD", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
