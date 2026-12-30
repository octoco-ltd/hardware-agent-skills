"""Screen both paths of a reversible two-layer differential pair on a saved KiCad board."""

import argparse
import hashlib
import json
import math
from itertools import combinations, pairwise
from pathlib import Path


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def side(a, b, p):
    """Signed cross product on integer KiCad coordinates."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def on(a, b, p):
    return (
        p[2] == a[2]
        and side(a, b, p) == 0
        and all(min(x, y) <= z <= max(x, y) for x, y, z in zip(a, b, p))
    )


def split(edges, anchors):
    """Split exact tees and pad taps. Do not invent a connection at an interior X."""
    points = set(anchors)
    planar = []
    for a, b in edges:
        need(a != b, "Zero-length track")
        need(a[2] in (0, 1) and b[2] in (0, 1), "Unexpected copper layer")
        if a[2] == b[2]:
            planar.append((a, b))
        else:
            need(a[:2] == b[:2], "Offset layer transition")
        points.update([a, b])
    for (a, b), (c, d) in combinations(planar, 2):
        if (
            a[2] == c[2]
            and side(a, b, c) * side(a, b, d) < 0
            and side(c, d, a) * side(c, d, b) < 0
        ):
            raise ValueError("Unsplit same-layer crossing")
    for a, b in edges:
        if a[2] != b[2]:
            yield [a, b]
        else:
            yield sorted(p for p in points if on(a, b, p))


def neighborhood(groups):
    # KiCad can report additional touching copper, e.g. either side of a
    # very short bend. Require every contact group to meet on this graph.
    reached = set(groups[0])
    pending = groups[1:]
    while pending:
        for index, group in enumerate(pending):
            if reached.intersection(group):
                reached.update(group)
                pending.pop(index)
                break
        else:
            raise ValueError("Native contact bypasses the centreline graph")


def paths(edges, pads, pins, contacts=()):
    """Return each inlet-to-target route and the leg left unused by that orientation."""
    need(
        len(set(pins)) == 3 and set(pins) <= pads.keys(), "Missing or repeated endpoint"
    )
    need(len(set(pads.values())) == len(pads), "Coincident pad centres")
    groups = list(split(edges, pads.values()))
    graph = {}
    for group in groups:
        for a, b in pairwise(group):
            need(
                b not in graph.setdefault(a, set()),
                "Duplicate or overlapping track or via",
            )
            graph[a].add(b)
            graph.setdefault(b, set()).add(a)
    need(set(pads.values()) <= graph.keys(), "Unrouted pad or off-centre landing")
    a, b, root = (pads[name] for name in pins)
    parent = {root: None}
    stack = [root]
    while stack:
        node = stack.pop()
        for child in graph[node]:
            if child != parent[node]:
                need(child not in parent, "Cycle or ambiguous route")
                parent[child] = node
                stack.append(child)
    need(len(parent) == len(graph), "Disconnected copper")
    groups.extend([point] for point in pads.values())
    for group in contacts:
        neighborhood([groups[i] for i in group])

    def walk(start):
        route = []
        while start != root:
            route.append((start, parent[start]))
            start = parent[start]
        return set(route)

    first, second = walk(a), walk(b)
    need(len(first | second) == len(graph) - 1, "Unaccounted branch or dangling via")
    return [(first, second - first), (second, first - second)]


def lengths(route, via_mm):
    count = sum(a[2] != b[2] for a, b in route)
    planar = math.fsum(math.dist(a[:2], b[:2]) / 1e6 for a, b in route)
    return {
        "planar_mm": planar,
        "via_count": count,
        "barrels_mm": count * via_mm,
        "total_mm": planar + count * via_mm,
    }


def screen(copper, a, b, to, via_mm, max_path, max_skew, max_stub, max_link, max_vias):
    nets = list(copper)
    need(len(nets) == 2 and all(nets), "Select two distinct named nets")
    need(
        all(len(row) == 2 for row in [a, b, to]) and len({*a, *b, *to}) == 6,
        "Specify six different pad names",
    )
    connector = a[0].rpartition(".")[0]
    need(
        connector and all(p.rpartition(".")[0] == connector for p in (*a, *b)),
        "The two orientations must belong to one connector",
    )
    numbers = tuple(p.rpartition(".")[2] for p in (*a, *b))
    if set(numbers) == {"A6", "A7", "B6", "B7"}:
        need(
            numbers == ("A6", "A7", "B6", "B7"),
            "Expected Type-C pin order A6/A7 then B6/B7",
        )
    need(math.isfinite(via_mm) and via_mm > 0, "Invalid through-via length")
    for limit in [max_path, max_skew, max_stub, max_link]:
        need(math.isfinite(limit) and limit >= 0, "Expected finite, nonnegative limits")
    need(
        max_path > 0 and type(max_vias) is int and max_vias >= 0,
        "Invalid path or via limit",
    )
    report = {
        "via_mm": via_mm,
        "limits": {
            "path_mm": max_path,
            "skew_mm": max_skew,
            "stub_mm": max_stub,
            "link_mm": max_link,
            "via_count": max_vias,
        },
        "orientations": {"A": {"nets": {}}, "B": {"nets": {}}},
        "links": {},
    }
    issues = []
    for net, start, other, end in zip(nets, a, b, to):
        data = copper[net]
        sources = {p for p in data["pads"] if p.rpartition(".")[0] == connector}
        need(
            sources == {start, other},
            f"{net}: check connector pin mapping and net names",
        )
        routes = paths(**data, pins=(start, other, end))
        link = lengths(routes[0][0] ^ routes[1][0], via_mm)
        report["links"][net] = link
        if link["total_mm"] > max_link:
            issues.append(f"{net}: inter-pad link exceeds limit")
        for key, pad, (active, stub) in zip(("A", "B"), (start, other), routes):
            result = lengths(active, via_mm)
            result.update(source=pad, target=end, stub=lengths(stub, via_mm))
            report["orientations"][key]["nets"][net] = result
            if result["total_mm"] > max_path:
                issues.append(f"{key} {net}: path exceeds limit")
            if result["via_count"] > max_vias:
                issues.append(f"{key} {net}: via count exceeds limit")
            if result["stub"]["total_mm"] > max_stub:
                issues.append(f"{key} {net}: unused branch exceeds limit")
    for key, row in report["orientations"].items():
        p, n = row["nets"].values()
        skew = abs(p["total_mm"] - n["total_mm"])
        row["skew_mm"] = skew
        if skew > max_skew:
            issues.append(f"{key}: path skew exceeds limit")
        if p["via_count"] != n["via_count"]:
            issues.append(f"{key}: unequal active via counts")
    return dict(report, review=issues)


def extract(board, k, name):
    """Read native copper. Track and pad positions use nanometres, without rounding."""
    faces = {k.F_Cu: 0, k.B_Cu: 1}

    def point(p, layer):
        need(layer in faces, "Unknown copper layer")
        return p.x, p.y, faces[layer]

    edges, items, pads = [], [], {}
    for zone in board.Zones():
        need(zone.GetIsRuleArea() or zone.GetNetname() != name, "Zone on selected net")
    for item in board.GetTracks():
        if item.GetNetname() != name:
            continue
        if item.GetClass() == "PCB_VIA":
            need(
                item.GetViaType() == k.VIATYPE_THROUGH
                and {item.TopLayer(), item.BottomLayer()} == set(faces),
                "Require full through vias",
            )
            edges.append(tuple(point(item.GetPosition(), layer) for layer in faces))
        else:
            need(item.GetClass() == "PCB_TRACK", "Require straight tracks")
            edges.append(
                (
                    point(item.GetStart(), item.GetLayer()),
                    point(item.GetEnd(), item.GetLayer()),
                )
            )
        items.append(item)
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() != name:
                continue
            ref = fp.GetReference() + "." + pad.GetNumber()
            layers = [layer for layer in faces if pad.IsOnLayer(layer)]
            need(
                ref not in pads
                and pad.GetNumber()
                and len(layers) == 1
                and pad.GetAttribute() == k.PAD_ATTRIB_SMD,
                "Require unique surface-mount pad names",
            )
            need(not pad.GetOffset().x and not pad.GetOffset().y, "Offset pad")
            pads[ref] = point(pad.GetPosition(), layers[0])
            items.append(pad)
    need(edges and pads, f"No routed copper or no pads on {name}")
    ids = {item.m_Uuid.AsString(): i for i, item in enumerate(items)}
    net = board.GetConnectivity()
    need(
        len(ids) == len(items)
        and {item.m_Uuid.AsString() for item in net.GetConnectedItems(items[0])}
        == ids.keys(),
        f"Native connectivity differs from selected copper on {name}",
    )
    contacts = []
    for i, item in enumerate(items):
        nearby = [*net.GetConnectedPads(item), *net.GetConnectedTracks(item)]
        need(
            all(n.m_Uuid.AsString() in ids for n in nearby), "Unexpected copper contact"
        )
        contacts.append([i, *[ids[n.m_Uuid.AsString()] for n in nearby]])
    return {"pads": pads, "edges": edges, "contacts": contacts}


def inspect(board, k, names, **options):
    need(board.GetCopperLayerCount() == 2, "Requires two copper layers")
    need(board.BuildConnectivity(), "KiCad could not build connectivity")
    netmap = {name: extract(board, k, name) for name in names}
    refs = [f.GetReference() for f in board.GetFootprints()]
    labels = [
        f.GetReference() + "." + p.GetNumber()
        for f in board.GetFootprints()
        for p in f.Pads()
    ]
    for endpoint in (*options["a"], *options["b"], *options["to"]):
        ref = endpoint.rpartition(".")[0]
        need(
            refs.count(ref) == 1 and labels.count(endpoint) == 1,
            "Missing or ambiguous pad " + endpoint,
        )
    report = screen(netmap, **options)
    report["board_thickness_mm"] = k.ToMM(board.GetDesignSettings().GetBoardThickness())
    return report


def main():
    import pcbnew as k

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("names", nargs=2, metavar="NET")
    for key in ("a", "b", "to"):
        parser.add_argument("--" + key, nargs=2, required=True, metavar=("POS", "NEG"))
    for key in ("via-mm", "max-path", "max-skew", "max-stub", "max-link"):
        parser.add_argument("--" + key, type=float, required=True)
    parser.add_argument("--max-vias", type=int, required=True)
    args = vars(parser.parse_args())
    path = args.pop("board")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    try:
        report = inspect(k.LoadBoard(str(path)), k, **args)
        need(hashlib.sha256(path.read_bytes()).hexdigest() == digest, "Board changed")
    except ValueError as exc:
        parser.error(str(exc))
    report.update(pcb_sha256=digest, kicad=k.GetBuildVersion())
    print(json.dumps(report, sort_keys=True, allow_nan=False, indent=2))
    return int(bool(report["review"]))


if __name__ == "__main__":
    raise SystemExit(main())
