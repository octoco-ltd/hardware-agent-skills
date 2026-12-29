"""Constant-voltage cycle average. Integrate startup and partial cycles separately. See SKILL.md for sources and limits."""

import argparse
import math


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", type=float, required=True, help="target runtime")
    capacity = parser.add_mutually_exclusive_group(required=True)
    capacity.add_argument("--mah", type=float, help="nominal pack capacity in mAh")
    capacity.add_argument("--usable-mah", type=float, help="already usable mAh at this profile")
    parser.add_argument("--usable", type=float, help="usable fraction (0, 1] with --mah")
    parser.add_argument("--battery-v", type=float, help="required for converted rails")
    parser.add_argument("--state", nargs=2, type=float, action="append", default=[],
                        metavar=("SECONDS", "BATTERY_MA"), help="repeat for each direct state")
    parser.add_argument("--rail-state", nargs=5, type=float, action="append", default=[],
                        metavar=("SECONDS", "RAIL_V", "RAIL_MA", "EFFICIENCY", "DIRECT_MA"),
                        help="repeat for each converted state, efficiency as fraction including losses")
    args = parser.parse_args()

    def check(value, name, *, allow_zero=False):
        if not math.isfinite(value) or value < 0 or (not allow_zero and value == 0):
            parser.error(f"invalid {name}: {value}")

    check(args.hours, "target hours")
    if args.mah is not None:
        if args.usable is None:
            parser.error("--mah requires --usable")
        check(args.mah, "capacity")
        check(args.usable, "usable fraction")
        if args.usable > 1:
            parser.error("usable fraction exceeds 1")
        available = args.mah * args.usable
    else:
        if args.usable is not None:
            parser.error("do not reduce an already usable capacity")
        available = args.usable_mah
    check(available, "usable capacity")
    if args.battery_v is not None:
        check(args.battery_v, "battery voltage")
    if args.rail_state and args.battery_v is None:
        parser.error("--rail-state requires --battery-v")

    states = list(args.state)
    for seconds, volts, ma, efficiency, direct in args.rail_state:
        check(volts, "rail voltage")
        check(ma, "rail current")
        check(efficiency, "efficiency")
        if efficiency > 1:
            parser.error("efficiency exceeds 1")
        check(direct, "direct current", allow_zero=True)
        states.append((seconds, volts * ma / args.battery_v / efficiency + direct))

    if not states:
        parser.error("provide at least one --state or --rail-state")
    for seconds, current in states:
        check(seconds, "duration")
        check(current, "battery current", allow_zero=True)
    duration = sum(s for s, _ in states)
    check(duration, "cycle time")
    average = sum(s * i for s, i in states) / duration
    check(average, "mean current")
    runtime = available / average
    needed = args.hours * average
    check(runtime, "runtime")
    check(needed, "required capacity")
    print(f"Cycle {duration:.8g} s")
    print("Cycle average only. Integrate startup and partial cycles separately.")
    print(f"Mean {average:.8g} mA")
    print(f"Peak state {max(i for _, i in states):.8g} mA (pulse capability unchecked)")
    print(f"Required usable {needed:.8g} mAh")
    if args.usable is not None:
        nominal = needed / args.usable
        check(nominal, "required nominal capacity")
        print(f"Required nominal {nominal:.8g} mAh")
    print(f"Charge-only runtime {runtime:.8g} h")
    print(f"Runtime margin {runtime - args.hours:+.8g} h")


if __name__ == "__main__":
    main()
