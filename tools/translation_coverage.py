"""Compare remaining Japanese XMB references in the original and rebuilt archives."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct

from arb import Archive
from text_xmb import catalog


LOCALE = re.compile(r"/lang_file_(jp|kr|us)")


def read_catalog(path):
    with path.open("rb") as stream:
        return catalog(Archive(stream))["files"]


def coverage(original, rebuilt):
    files = {}
    regions = {name: Counter() for name in ("jp", "kr", "us", "other")}
    for asset in sorted(set(original) | set(rebuilt)):
        locale = LOCALE.search(asset)
        region = locale[1] if locale else "other"
        before = {row["node"]: row["jp"] for row in original.get(asset, ())}
        after = {row["node"]: row["jp"] for row in rebuilt.get(asset, ())}
        removed = sorted(before.keys() - after.keys())
        changed = sorted(node for node in after if node not in before or before[node] != after[node])
        counts = {"original": len(before), "remaining": len(after), "replaced": len(removed),
                  "new_or_changed_japanese": len(changed)}
        regions[region].update(counts)
        files[asset] = {**counts, "remaining_nodes": sorted(after), "unexpected_nodes": changed}
    return {"locales": {region: dict(counts) for region, counts in regions.items()}, "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="original game.arb")
    parser.add_argument("rebuilt", type=Path, help="test build game.arb")
    parser.add_argument("--output", type=Path, help="write report with node IDs and counts")
    args = parser.parse_args()
    try:
        result = coverage(read_catalog(args.original), read_catalog(args.rebuilt))
        for region, row in result["locales"].items():
            if row:
                print(f"{region}: {row['replaced']} replaced, {row['remaining']} of {row['original']} Japanese refs remain, "
                      f"{row['new_or_changed_japanese']} new or changed Japanese refs")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as output:
                json.dump(result, output, indent=2)
                output.write("\n")
    except (OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
