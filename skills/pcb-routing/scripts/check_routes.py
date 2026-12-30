"""Audit an external router against planned endpoints, track limits and native KiCad 10 DRC."""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def unique(pairs):
    row = {}
    for k, v in pairs:
        if k in row:
            raise ValueError("duplicate key")
        row[k] = v
    return row


def label(value):
    return isinstance(value, str) and bool(value.strip())


def validate(plan):
    if not isinstance(plan, dict) or not plan:
        raise ValueError("no targets")
    seen = set()
    for name, rule in plan.items():
        if (not label(name) or not isinstance(rule, dict)
                or set(rule) != {"pins", "track_layers", "min_width_mm", "max_vias"}):
            raise ValueError("invalid net or rule")
        pins = rule["pins"]
        layers = rule["track_layers"]
        width = rule["min_width_mm"]
        limit = rule["max_vias"]
        if (not isinstance(pins, list) or len(pins) < 2 or not isinstance(layers, list)
                or not layers or not all(label(x) and x.endswith(".Cu") for x in layers)
                or len(set(layers)) != len(layers)
                or type(width) not in (int, float) or not math.isfinite(width) or width <= 0
                or type(limit) is not int or limit < 0):
            raise ValueError("invalid limits")
        for pin in pins:
            if (not isinstance(pin, list) or len(pin) != 2 or not all(map(label, pin))
                    or tuple(pin) in seen):
                raise ValueError("invalid or repeated pin")
            seen.add(tuple(pin))


def snapshot(board, names):
    nets = {name: {"pins": [], "tracks": [], "vias": 0} for name in names}
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            name = pad.GetNetname()
            if name in nets:
                nets[name]["pins"].append([footprint.GetReference(), pad.GetNumber()])
    for item in board.GetTracks():
        name = item.GetNetname()
        if name not in nets:
            continue
        if item.GetClass() == "PCB_VIA":
            nets[name]["vias"] += 1
        elif item.GetClass() == "PCB_TRACK":
            nets[name]["tracks"].append((board.GetLayerName(item.GetLayer()),
                                         item.GetWidth() / 1e6, item.GetLength() / 1e6))
        else:
            raise ValueError("unsupported route geometry")
    return nets


def inspect(plan, nets):
    validate(plan)
    output = {}
    for name, rule in plan.items():
        actual = nets[name]
        tracks = actual["tracks"]
        issues = []
        if sorted(rule["pins"]) != sorted(actual["pins"]):
            issues.append("pin inventory differs")
        if not tracks or any(length <= 0 for _, _, length in tracks):
            issues.append("missing or zero-length track")
        if any(layer not in rule["track_layers"] for layer, _, _ in tracks):
            issues.append("unexpected track layer")
        if any(width < rule["min_width_mm"] for _, width, _ in tracks):
            issues.append("narrow track")
        if actual["vias"] > rule["max_vias"]:
            issues.append("via limit")
        output[name] = dict(pins=len(actual["pins"]), tracks=len(tracks), vias=actual["vias"],
                            total_track_mm=round(math.fsum(t[2] for t in tracks), 6),
                            review=issues)
    return output


def native_report(data, board_name):
    if (data["source"] != board_name or not data["kicad_version"].startswith("10.")
            or set(data["included_severities"]) != {"error", "warning", "exclusion"}):
        raise ValueError("wrong report")
    result = {}
    for key in ("unconnected_items", "schematic_parity", "violations", "ignored_checks"):
        if not isinstance(data[key], list):
            raise ValueError("incomplete report")
        result[key] = len(data[key])
    return result


def drc(board):
    with TemporaryDirectory() as tmp:
        out = Path(tmp) / "native.json"
        run = subprocess.run(
            ["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all",
             "--schematic-parity", "-o", str(out), str(board)],
            check=True, capture_output=True, timeout=300, env=dict(os.environ, LC_ALL="C"),
        )
        # KiCad 10 can exit zero and write an empty parity array when loading
        # the schematic failed. Require the CLI's completion counts as well.
        counts = native_report(json.loads(out.read_bytes(), object_pairs_hook=unique), board.name)
        expected = [
            f"Found {counts['violations']} violations".encode(),
            f"Found {counts['unconnected_items']} unconnected items".encode(),
            f"Found {counts['schematic_parity']} schematic parity issues".encode(),
        ]
        lines = run.stdout.splitlines()
        if (run.stderr.strip() or lines[:-1] != expected
                or not lines[-1].startswith(b"Saved DRC Report to ")):
            raise ValueError("cannot confirm native DRC and schematic parity completion")
        return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        import pcbnew as k

        board = args.board.resolve()
        if board.suffix != ".kicad_pcb" or not k.GetBuildVersion().startswith("10."):
            raise ValueError("expected KiCad 10")
        inputs = [board, board.with_suffix(".kicad_pro"), board.with_suffix(".kicad_sch"),
                  args.plan.resolve()]
        rules = board.with_suffix(".kicad_dru")
        if rules.exists():
            inputs.append(rules)

        def hashes():
            return [hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs]

        before = hashes()
        plan = json.loads(args.plan.read_bytes(), object_pairs_hook=unique)
        validate(plan)
        pcb = k.LoadBoard(str(board))
        results = inspect(plan, snapshot(pcb, plan))
        counts = drc(board)
        if hashes() != before or rules.exists() != (rules in inputs):
            raise ValueError("input changed")
    except (ImportError, OSError, subprocess.SubprocessError, ValueError, AttributeError, KeyError,
            RuntimeError, TypeError, RecursionError, OverflowError):
        print("Cannot verify routes. Check the plan, board, matching project and KiCad 10 tools.",
              file=sys.stderr)
        return 2
    print(json.dumps(dict(board_sha256=before[0], plan_sha256=before[3],
                          native=counts, selected_nets=results), indent=2, allow_nan=False))
    return int(any(counts.values()) or any(row["review"] for row in results.values()))


if __name__ == "__main__":
    sys.exit(main())
