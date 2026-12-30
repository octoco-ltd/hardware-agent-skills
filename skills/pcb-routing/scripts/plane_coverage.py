"""Locate trace centrelines outside an opposite-side filled zone on a two-layer board."""

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import shapely as sh


def need(condition, message):
    if not condition:
        raise ValueError(message)


def filled(outlines):
    """Keep holes and check the area of each KiCad contour after unbridging."""
    patches = []
    for shell, holes in outlines:
        raw = sh.Polygon(shell, holes)
        # KiCad can join a hole to its outline with a retraced zero-width cut.
        poly = raw if raw.is_valid else raw.buffer(0)
        need(
            poly.is_valid
            and poly.area > 0
            and math.isclose(poly.area, raw.area, rel_tol=1e-9),
            "Ambiguous reference polygon",
        )
        patches.append(poly)
    return sh.union_all(patches)


def measure(segments, plane, terminals, clearance):
    """All coordinates and lengths in mm. Only count an opening met at its own centre."""
    need(math.isfinite(clearance) and clearance >= 0, "Invalid terminal clearance")
    need(segments, "No segments")
    lines = [sh.LineString(pair) for pair in segments]
    need(all(line.is_valid and line.length > 0 for line in lines), "Invalid segment")
    allowances = defaultdict(list)
    for kind, centre, radius in terminals:
        need(
            kind in ("via", "pth")
            and math.isfinite(radius)
            and radius > 0
            and all(math.isfinite(v) for v in centre),
            "Invalid through termination",
        )
        point = sh.Point(centre)
        disk = point.buffer(radius + clearance, quad_segs=128)
        # Follow short bends within this opening. A nearby pass on the same net
        # does not qualify if it would first have to leave the opening.
        seen = set()
        reached = {tuple(centre)}
        while True:
            before = len(reached)
            for i, line in enumerate(lines):
                if i in seen or not (
                    line.covers(point) or reached.intersection(line.coords)
                ):
                    continue
                seen.add(i)
                allowances[i].append((kind, disk))
                reached.update(xy for xy in line.coords if disk.covers(sh.Point(xy)))
            if before == len(reached):
                break
    covered = via = hole = outside = 0.0
    spans = []
    for i, line in enumerate(lines):
        missing = line - plane
        covered += line.length - missing.length
        for kind, disk in allowances[i]:
            before = missing.length
            missing = missing - disk
            if kind == "via":
                via += before - missing.length
            else:
                hole += before - missing.length
        outside += missing.length
        for part in sh.get_parts(missing):
            if part.length > 0:
                spans.append([list(xy) for xy in part.coords])
    length = math.fsum(line.length for line in lines)
    need(
        math.isclose(length, sh.union_all(lines).length, rel_tol=1e-10),
        "Overlapping tracks",
    )
    return {
        "length_mm": length,
        "covered_mm": covered,
        "own_via_mm": via,
        "own_pth_mm": hole,
        "outside_mm": outside,
        "outside_spans_mm": spans,
        "reference_zone_present": not plane.is_empty,
    }


def inspect(board, k, reference, nets, clearance):
    need(
        reference.strip()
        and nets
        and reference not in nets
        and len(set(nets)) == len(nets)
        and all(name.strip() for name in nets),
        "Choose distinct reference and signal nets",
    )
    faces = {k.F_Cu: k.B_Cu, k.B_Cu: k.F_Cu}
    need(
        board.GetCopperLayerCount() == 2
        and set(board.GetEnabledLayers().CuStack()) == set(faces),
        "Two enabled copper layers required",
    )

    def xy(p):
        return k.ToMM(p.x), k.ToMM(p.y)

    outlines = defaultdict(list)
    for owner in (board, *board.GetFootprints()):
        for z in owner.Zones():
            if z.GetIsRuleArea() or z.GetNetname() != reference:
                continue
            for layer in z.GetLayerSet().CuStack():
                need(
                    z.IsFilled() and z.HasFilledPolysForLayer(layer),
                    "Unfilled reference zone",
                )
                g = z.GetFilledPolysList(layer)
                need(g.OutlineCount() > 0 and g.Area() > 0, "Empty reference zone")
                for i in range(g.OutlineCount()):
                    shell = [xy(p) for p in g.COutline(i).CPoints()]
                    holes = [
                        [xy(p) for p in g.CHole(i, h).CPoints()]
                        for h in range(g.HoleCount(i))
                    ]
                    outlines[layer].append((shell, holes))
    need(outlines, "No saved copper zone for reference")
    planes = {layer: filled(outlines[layer]) for layer in faces}
    terminals = defaultdict(list)
    tracks = defaultdict(list)
    for obj in board.GetTracks():
        name = obj.GetNetname()
        if name not in nets:
            continue
        if obj.GetClass() == "PCB_VIA":
            need(
                obj.GetViaType() == k.VIATYPE_THROUGH
                and {obj.TopLayer(), obj.BottomLayer()} == set(faces),
                "Unsupported via",
            )
            for layer, opposite in faces.items():
                terminals[name, layer].append(
                    ("via", xy(obj.GetPosition()), k.ToMM(obj.GetWidth(opposite)) / 2)
                )
        else:
            need(
                obj.GetClass() == "PCB_TRACK" and obj.GetLayer() in faces,
                "Straight outer tracks only",
            )
            tracks[name, obj.GetLayer()].append((xy(obj.GetStart()), xy(obj.GetEnd())))
    unsupported = []
    for pad in board.GetPads():
        name = pad.GetNetname()
        if name not in nets or pad.GetAttribute() != k.PAD_ATTRIB_PTH:
            continue
        for layer, opposite in faces.items():
            size = pad.GetSize(opposite)
            if (
                pad.GetShape(opposite) != k.PAD_SHAPE_CIRCLE
                or size.x != size.y
                or xy(pad.GetOffset(opposite)) != (0, 0)
                or not pad.IsOnLayer(opposite)
            ):
                unsupported.append(
                    pad.GetParentFootprint().GetReference() + "." + pad.GetNumber()
                )
                continue
            terminals[name, layer].append(
                ("pth", xy(pad.GetPosition()), k.ToMM(size.x) / 2)
            )
    by_net = {}
    review = []
    for net in nets:
        rows = {}
        for layer, opposite in faces.items():
            if (net, layer) not in tracks:
                continue
            label = board.GetLayerName(layer)
            row = measure(
                tracks[net, layer], planes[opposite], terminals[net, layer], clearance
            )
            row["reference_layer"] = board.GetLayerName(opposite)
            rows[label] = row
            if row["outside_mm"] > 0:
                review.append(f"{net} {label}: inspect uncovered travel")
            if row["own_via_mm"] + row["own_pth_mm"] > 0:
                review.append(f"{net} {label}: inspect return around own openings")
        need(rows, f"No routed segments on requested net {net}")
        by_net[net] = rows
    if unsupported:
        review.append(
            "No opening allowance for unsupported pads: "
            + ", ".join(sorted(set(unsupported)))
        )
    return {
        "reference": reference,
        "clearance_mm": clearance,
        "signals": by_net,
        "review": review,
    }


def main():
    import pcbnew as k

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("nets", nargs="+")
    parser.add_argument("--reference", required=True)
    parser.add_argument("--clearance", required=True, type=float)
    args = parser.parse_args()
    try:
        digest = hashlib.sha256(args.board.read_bytes()).hexdigest()
        report = inspect(
            k.LoadBoard(str(args.board)), k, args.reference, args.nets, args.clearance
        )
        need(
            digest == hashlib.sha256(args.board.read_bytes()).hexdigest(),
            "Board changed",
        )
    except (ValueError, RuntimeError, OSError, sh.errors.GEOSException) as exc:
        parser.error(str(exc))
    report.update(kicad=k.GetBuildVersion(), pcb_sha256=digest)
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    return int(bool(report["review"]))


if __name__ == "__main__":
    raise SystemExit(main())
