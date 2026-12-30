"""Check the steady voltage and current margins along one passive DC supply path."""

import argparse
import json
from decimal import Decimal, DecimalException, Inexact, localcontext
from pathlib import Path


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def fields(obj, required):
    if not isinstance(obj, dict) or set(obj) != set(required):
        raise ValueError(f"expected exactly {', '.join(required)}")


def number(value):
    return isinstance(value, Decimal) and value.is_finite() and value >= 0


def bounds(obj, key):
    pair = obj[key]
    if (not isinstance(pair, list) or len(pair) != 2 or not all(map(number, pair))
            or pair[0] > pair[1]):
        raise ValueError(f"{key} requires two finite nonnegative numbers in ascending order")
    return pair


def screen(data):
    fields(data, ("source_V", "path"))
    low, high = bounds(data, "source_V")
    path = data["path"]
    if not low or not isinstance(path, list) or not path:
        raise ValueError("provide positive source voltage and at least one receiving node")

    # The series element before a tap carries its load and all subsequent loads.
    currents = {}
    min_ma = max_ma = Decimal(0)
    for node in reversed(path):
        fields(node, ("name", "local_mA", "limit_mA", "loop_ohm", "drop_V", "operating_V"))
        name = node["name"]
        if (not isinstance(name, str) or not name.strip() or not name.isprintable()
                or name != name.strip() or name in currents):
            raise ValueError("expected unique nonempty node names without outer whitespace")
        if not number(node["limit_mA"]) or not node["limit_mA"]:
            raise ValueError(f"{name} requires a positive limit_mA")
        local_min, local_max = bounds(node, "local_mA")
        min_ma += local_min
        max_ma += local_max
        currents[name] = min_ma, max_ma

    rows = []
    for node in path:
        name = node["name"]
        min_ma, max_ma = currents[name]
        r_min, r_max = bounds(node, "loop_ohm")
        drop_min, drop_max = bounds(node, "drop_V")
        floor, ceiling = bounds(node, "operating_V")
        if not ceiling:
            raise ValueError(f"{name} requires a positive operating ceiling")
        low -= drop_max + max_ma * r_max / 1000
        high -= drop_min + min_ma * r_min / 1000
        below = low - floor
        above = ceiling - high
        current = node["limit_mA"] - max_ma
        margins = (below, above, current)
        status = "FAIL" if min(margins) < 0 else "WARN" if 0 in margins else "PASS"
        rows.append((status, f"{name} {low}..{high} V, {min_ma}..{max_ma} mA, "
                     f"margins low {below} V, high {above} V, current {current} mA"))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="one mode, see examples/remote-sensor.json")
    args = parser.parse_args()
    try:
        with localcontext() as ctx:
            # Reject lost precision instead of rounding a tiny miss to equality.
            ctx.traps[Inexact] = True
            data = json.loads(args.file.read_text(encoding="utf-8"), parse_int=Decimal,
                              parse_float=Decimal, object_pairs_hook=unique)
            rows = screen(data)
    except (OSError, ValueError, DecimalException, RecursionError) as exc:
        parser.error(f"invalid DC path: {exc}")
    print("Steady DC bounds only. Startup, transients and input evidence unchecked.")
    for status, details in rows:
        print(status, details)
    return int(any(status != "PASS" for status, _ in rows))


if __name__ == "__main__":
    raise SystemExit(main())
