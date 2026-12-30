"""List explicit board DRC suppressions and optionally stage a private review copy."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate project field")
    return result


def check_path(path):
    if ".." in path.parts or any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("Use plain paths without symlinks or parent traversals")


def inventory(project):
    settings = project["board"]["design_settings"]
    rules = settings["rule_severities"]
    exclusions = settings["drc_exclusions"]
    if not isinstance(rules, dict) or not rules or not isinstance(exclusions, list):
        raise ValueError("Incomplete DRC settings")
    for key, severity in rules.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", key) or severity not in ("error", "warning", "ignore"):
            raise ValueError("Unknown rule format")

    # Legacy records are strings. Newer ones pair the serialized marker with
    # a private comment. Only disclose known keys from the marker prefix.
    counts = Counter()
    for record in exclusions:
        if isinstance(record, list) and len(record) == 2 and isinstance(record[1], str):
            record = record[0]
        if not isinstance(record, str) or not record:
            raise ValueError("Unknown exclusion format")
        prefix, sep, _ = record.partition("|")
        counts[prefix if sep and prefix in rules else "<unclassified>"] += 1
    return {
        "ignored_rules": sorted(key for key, severity in rules.items() if severity == "ignore"),
        "exclusion_count": len(exclusions),
        "exclusions_by_rule": dict(counts),
    }


def stage(source, directory, project, ignored):
    check_path(directory)
    files = [source.with_suffix(".kicad_pcb")]
    custom = source.with_suffix(".kicad_dru")
    check_path(custom)  # Includes dangling links.
    if custom.exists():
        files.append(custom)
    for item in files:
        check_path(item)
        if not item.is_file():
            raise ValueError("Missing board or custom rules")
    settings = project["board"]["design_settings"]
    for key in ignored:
        settings["rule_severities"][key] = "warning"
    settings["drc_exclusions"] = []
    data = json.dumps(project, allow_nan=False, indent=2).encode() + b"\n"

    # Exclusive directory creation. Write the project last so an interrupted
    # board copy never leaves a complete-looking project.
    directory.mkdir(mode=0o700)
    for item in files:
        with (directory / item.name).open("xb") as dest:
            dest.write(item.read_bytes())
    with (directory / source.name).open("xb") as dest:
        dest.write(data)
    return [source.suffix, *(item.suffix for item in files)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("project", type=Path)
    parser.add_argument("--review-copy", type=Path, metavar="NEW_DIR",
                        help="copy the board with ignored rules promoted and exclusions removed")
    args = parser.parse_args(argv)
    try:
        source = args.project
        check_path(source)
        if source.suffix != ".kicad_pro" or not source.is_file():
            raise ValueError("Expected a native project")
        project = json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=unique)
        json.dumps(project, allow_nan=False)  # Reject non-finite numbers even in read-only mode.
        report = inventory(project)
        if args.review_copy is not None:
            report["staged"] = stage(source, args.review_copy, project, report["ignored_rules"])
    except (OSError, KeyError, TypeError, ValueError, RecursionError):
        # Parsing and I/O exceptions can contain private project data.
        print("Cannot verify DRC settings or stage review. Check native fields, file types, "
              "paths and a fresh destination. Discard any partial copy.", file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True))
    return int(bool(report["ignored_rules"] or report["exclusion_count"]))


if __name__ == "__main__":
    sys.exit(main())
