"""Triage a proposed deviation. Engineering evidence and release authority stay external."""

import argparse
import json
from pathlib import Path

CHOICES = {
    "kind": ("required", "recommendation", "preference"),
    "impact": ("damage", "intermittent", "quality", "comfort"),
    "likelihood": ("high", "medium", "low", "unknown"),
    "scope": ("bench", "release"),
    "margin": ("bounded", "unknown", "violated"),
}


def supplied(value):
    return value.strip().casefold() not in {
        "",
        "-",
        "tbd",
        "todo",
        "n/a",
        "none",
        "unknown",
        "pending",
    }


def assess(row):
    fields = {*CHOICES, "reason", "check", "evidence"}
    if not isinstance(row, dict) or fields != set(row):
        raise ValueError("Expected exactly " + ", ".join(sorted(fields)))
    for key, value in row.items():
        if not isinstance(value, str) or key in CHOICES and value not in CHOICES[key]:
            raise ValueError("Invalid " + key)
    if not supplied(row["reason"]):
        raise ValueError(
            "Explain the application and reason for departing from the target"
        )
    if row["kind"] == "required":
        return "required"
    risk, impact = row["likelihood"], row["impact"]
    if impact == "damage" or impact != "comfort" and risk in ("high", "medium"):
        return "hold"
    bench = row["scope"] == "bench"
    check = supplied(row["check"])
    bounded = risk == "low" and row["margin"] == "bounded" and supplied(row["evidence"])
    if impact == "intermittent":
        return "trial" if bench and check and bounded else "hold"
    if bounded and check:
        return "accept"
    return "trial" if bench and check else "hold"


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key in review")
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    args = parser.parse_args()
    try:
        rows = json.loads(args.review.read_text(), object_pairs_hook=unique)
        if not isinstance(rows, dict) or not rows or not all(k.strip() for k in rows):
            raise ValueError("Supply one or more named deviations")
        results = {key: assess(row) for key, row in rows.items()}
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(results, sort_keys=True, indent=2))
    return int(any(x != "accept" for x in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
