"""Compare like-for-like routing attempts without treating a router timeout as proof."""

import argparse
import json
from pathlib import Path

REVIEW = ("returns", "impedance", "assembly", "thermal", "fabrication")
METRICS = ("opens", "shorts", "drc_errors", "parity_errors", "erc_errors")


def compare(doc):
    def require(test, label):
        if not test:
            raise ValueError(label)

    def named(value):
        return isinstance(value, str) and bool(value.strip())

    require(
        named(doc["basis"]),
        "Describe product, equivalent function, size, rules and purchase volume",
    )
    require(
        named(doc["part_evidence"]),
        "Record SheetsData or primary-source evidence and gaps",
    )
    groups = {}
    selected = []
    unresolved = []
    for row in doc["trials"]:
        layers = row["layers"]
        require(
            type(layers) is int and layers >= 2 and layers % 2 == 0,
            "Use even copper counts starting at two",
        )
        require(
            named(row["change"]) and named(row["evidence"]),
            "Describe the change and its measured evidence",
        )
        group = groups.setdefault(layers, {})
        require(
            row["change"] not in group and row["evidence"] not in group.values(),
            "Duplicate routing attempt",
        )
        group[row["change"]] = row["evidence"]
        metrics = [row.get(n) for n in METRICS]
        require(
            all(x is None or type(x) is int and x >= 0 for x in metrics),
            "Invalid solver or CAD metric",
        )
        verdict = row["verdict"]
        require(verdict in ("violations", "open", "routed"), "Unrecognized verdict")
        if verdict == "violations":
            require(
                any(x for x in metrics),
                "A failed trial needs at least one recorded violation",
            )
            continue
        if verdict == "open":
            unresolved.append(layers)
            continue
        require(
            all(x == 0 for x in metrics),
            "A routed trial needs every electrical count at zero",
        )
        require(
            all(row.get(k) in ("pass", "fail", "unknown") for k in REVIEW),
            "Rate all product checks",
        )
        if any(row[k] == "fail" for k in REVIEW):
            continue
        if any(row[k] == "unknown" for k in REVIEW):
            unresolved.append(layers)
        else:
            selected.append(layers)
    require(groups, "Supply trials")
    limit = min(selected) if selected else max(groups)
    missing = [n for n in range(2, limit, 2) if len(groups.get(n, {})) < 2]
    return {
        "lowest_reviewed_layers": min(selected, default=None),
        "need_more_attempts": missing,
        "open_at_or_below_candidate": sorted(
            {n for n in unresolved if n <= limit and n not in selected}
        ),
        "status": "HOLD"
        if not selected or missing or any(n < limit for n in unresolved)
        else "REVIEW",
        "scope": "Recorded attempts only. Confirm quotes, process capability and physical performance.",
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("study", type=Path)
    try:
        outcome = compare(json.loads(ap.parse_args().study.read_text(encoding="utf-8")))
    except (ValueError, KeyError, OSError, AttributeError, TypeError) as e:
        ap.error(str(e))
    print(json.dumps(outcome, indent=2))
    raise SystemExit(int(outcome["status"] != "REVIEW"))
