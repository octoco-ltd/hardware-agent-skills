"""Screen short, same-face paths through the copper of a saved KiCad board."""

import argparse
import json
import math
from hashlib import sha256
from heapq import heappop, heappush
from pathlib import Path


def extract(board, k, names):
    """Export geometry with KiCad's own Python. Keep the analysis environment separate."""

    def xy(point):
        return [k.ToMM(point.x), k.ToMM(point.y)]

    def polygons(geometry):
        for i in range(geometry.OutlineCount()):
            if geometry.HoleCount(i):
                raise ValueError("Non-fractured contours require manual review")
            yield [xy(point) for point in geometry.COutline(i).CPoints()]

    pads = [
        (fp.GetReference() + "." + pad.GetNumber(), pad)
        for fp in board.GetFootprints()
        for pad in fp.Pads()
    ]
    if len(set(names)) != 2:
        raise ValueError("Use two different pad names")
    ends = []
    for name in names:
        matches = [pad for ref, pad in pads if ref == name]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous pad {name}")
        ends.append(matches[0])
    nets = {pad.GetNetname() for pad in ends}
    if len(nets) != 1 or not all(nets):
        raise ValueError("Select two pads with the same named net")
    net = nets.pop()
    faces = [
        layer for layer in (k.F_Cu, k.B_Cu) if all(pad.IsOnLayer(layer) for pad in ends)
    ]
    if len(faces) != 1 or any(pad.GetAttribute() != k.PAD_ATTRIB_SMD for pad in ends):
        raise ValueError("Use two surface-mount pads on the same face")
    layer = faces[0]
    contours, holes, lines = [], [], []
    for _, pad in pads:
        drill = pad.GetDrillSize()
        if drill.x or drill.y:
            if drill.x != drill.y or pad.GetOffset().x or pad.GetOffset().y:
                raise ValueError("Slotted or offset holes require manual review")
            holes.append((xy(pad.GetPosition()), k.ToMM(drill.x)))
        if pad.IsOnLayer(layer) and pad.GetNetname() == net:
            contours.extend(polygons(pad.GetEffectivePolygon(layer)))
    for item in board.GetTracks():
        if not item.IsOnLayer(layer):
            continue
        if item.GetClass() == "PCB_VIA":
            holes.append((xy(item.GetPosition()), k.ToMM(item.GetDrillValue())))
        elif item.GetNetname() == net:
            if item.GetClass() != "PCB_TRACK":
                raise ValueError("Inspect arcs manually")
            lines.append(
                (xy(item.GetStart()), xy(item.GetEnd()), k.ToMM(item.GetWidth()))
            )
    for zone in board.Zones():
        if (
            zone.IsOnLayer(layer)
            and not zone.GetIsRuleArea()
            and zone.GetNetname() == net
        ):
            if not zone.IsFilled():
                raise ValueError("Refill zones, save and repeat")
            contours.extend(polygons(zone.GetFilledPolysList(layer)))
    return {
        "net": net,
        "face": board.GetLayerName(layer),
        "pads": names,
        "ends": [xy(pad.GetPosition()) for pad in ends],
        "holes": holes,
        "contours": contours,
        "lines": lines,
    }


def copper(data):
    import shapely as sh

    shapes = []
    for points in data["contours"]:
        original = sh.Polygon(points)
        # Fractured KiCad fills traverse a bridge twice to exclude each hole.
        solid = original.buffer(0)
        if not solid.area or abs(original.area - solid.area) > 1e-6:
            raise ValueError("Ambiguous fill or pad polygon")
        shapes.append(solid)
    shapes.extend(sh.LineString([a, b]).buffer(d / 2) for a, b, d in data["lines"])
    # Remove even the same-net holes. Omit via annuli as possible paths.
    drills = [
        sh.Point(p).buffer(d / 2 / math.cos(math.pi / 64), quad_segs=16)
        for p, d in data["holes"]
    ]
    return sh.union_all(shapes).difference(sh.union_all(drills))


def screen(solid, start, end, limit, step):
    """Search bounded grid then verify the complete candidate against the copper."""
    import numpy as np
    import shapely as sh

    if not all(math.isfinite(n) and n > 0 for n in (limit, step)) or step > limit:
        raise ValueError("Specify positive finite grid and length in mm")
    if not all(math.isfinite(n) for n in (*start, *end)) or start == end:
        raise ValueError("Check endpoint anchors")
    if math.dist(start, end) > limit:
        return None
    # Bound the search around the starting pad. Subtract one grid unit
    # of space from each copper edge to avoid point contacts or corner jumps.
    radius = math.ceil(limit / step) + 1
    if radius > 1200:
        raise ValueError("Use a smaller search budget or a coarser grid")
    axis = np.arange(-radius, radius + 1) * step
    xs = axis + start[0]
    ys = axis + start[1]
    domain = solid.intersection(
        sh.box(xs[0] - step, ys[0] - step, xs[-1] + step, ys[-1] + step)
    )
    inner = domain.buffer(-step)
    sh.prepare(inner)
    ok = sh.contains_xy(inner, xs[None, :], ys[:, None])
    if not ok[radius, radius] or not inner.contains(sh.Point(end)):
        return None
    initial = (radius, radius)
    costs = {initial: 0}
    prev = {initial: None}
    queue = [(math.dist(start, end), 0, initial)]
    while queue:
        estimate, cost, here = heappop(queue)
        if estimate > limit + 1e-9:
            break
        if cost > costs[here]:
            continue
        x, y = here
        if estimate - cost <= step:
            points = [end]
            while here is not None:
                a, b = here
                points.append((xs[a], ys[b]))
                here = prev[here]
            route = sh.LineString(points[::-1])
            if route.length <= limit + 1e-9 and domain.contains_properly(route):
                return route.length
            return None
        for dx, dy in (
            (1, 0),
            (0, 1),
            (-1, 0),
            (0, -1),
            (1, 1),
            (-1, 1),
            (1, -1),
            (-1, -1),
        ):
            nxt = (a, b) = (x + dx, y + dy)
            d = cost + step * math.hypot(dx, dy)
            if d > limit or not ok[b, a] or d >= costs.get(nxt, math.inf):
                continue
            costs[nxt] = d
            prev[nxt] = here
            heappush(queue, (d + math.dist((xs[a], ys[b]), end), d, nxt))
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("geometry", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--extract", nargs=2, metavar=("FROM", "TO"))
    action.add_argument("--limit-mm", type=float)
    parser.add_argument("--grid-mm", type=float, default=0.025)
    args = parser.parse_args()
    digest = sha256(args.board.read_bytes()).hexdigest()
    if args.extract:
        import pcbnew as k

        data = extract(k.LoadBoard(str(args.board)), k, args.extract)
        data["sha256"] = digest
        with args.geometry.open("x") as out:
            json.dump(data, out, allow_nan=False)
        return
    data = json.loads(args.geometry.read_text())
    if digest != data["sha256"]:
        raise ValueError("Board changed since extraction")
    start, end = data["ends"]
    length = screen(copper(data), start, end, args.limit_mm, args.grid_mm)
    result = {key: data[key] for key in ("sha256", "net", "pads", "face")}
    result.update(
        anchor_mm=math.dist(start, end),
        candidate_mm=length,
        grid_mm=args.grid_mm,
        limit_mm=args.limit_mm,
        status="review" if length is None else "path found",
    )
    print(json.dumps(result, allow_nan=False))
    if length is None:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
