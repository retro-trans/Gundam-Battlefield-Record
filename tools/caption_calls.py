"""Trace caption groups called by stock Battlefield Record mission events."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import struct

from arb import Archive
from captions import label_key, parse
from text_lua import fpk_entries
from text_xmb import JAPANESE, Xmb


EVENT_LAYOUTS = {b"EVN0": (18, 12), b"EVN2": (22, 16)}
CAPTION_ACTION = 25


def caption_calls(data):
    size, columns, count = struct.unpack_from(">IHH", data, 24)
    kind = bytes(data[16:20])
    layout = EVENT_LAYOUTS.get(kind)
    if (data[:4] != b"BCsv" or layout is None or columns != layout[0]
            or size != columns * 4 or 32 + size * count > len(data)):
        raise ValueError("Unsupported mission event table layout")
    calls = defaultdict(list)
    for offset in range(32, 32 + size * count, size):
        row = struct.unpack_from(f">{columns}i", data, offset)
        if row[11] == CAPTION_ACTION:
            calls[row[layout[1]]].append(row[0])
    return kind.decode("ascii"), calls


def inspect_mission(archive, mission):
    caption_path = f"game/caption/caption{mission}.cap"
    package_path = f"game/mission_param/m{mission}_data.fpk"
    caption = parse(archive.read(archive.by_path[caption_path]))
    package = archive.read(archive.by_path[package_path])
    event_path = f"m{mission}_event.evt"
    result = {"mission": mission, "caption_asset": caption_path,
              "event_package": package_path, "event_member": None}
    calls = None
    members = dict(fpk_entries(package)) if package else {}
    if members:
        if event_path not in members:
            raise ValueError(f"Missing {event_path} in {package_path}")
        result["event_member"] = event_path
        result["event_format"], calls = caption_calls(members[event_path])

    locales = {}
    for region in ("jp", "kr", "us"):
        path = f"game/language/lang_file_{region}04_{mission}.xmb"
        if path in archive.by_path:
            table = Xmb(archive.read(archive.by_path[path]))
            by_key = defaultdict(list)
            for ref in table.strings.values():
                by_key[ref.key].append(ref)
            locales[region] = by_key

    groups = []
    indexed_groups = set()
    for group in caption["groups"]:
        name = group["group"]
        numeric = re.fullmatch(fr"M{mission}_(\d{{4}})", name)
        events = None
        if numeric:
            number = int(numeric[1])
            indexed_groups.add(number)
            if calls is not None:
                events = calls.get(number, [])
        cues = []
        for index in group["cues"]:
            cue = dict(caption["cues"][index])
            key = label_key(cue["label"])
            cue["local_text"] = {
                region: [{"node": ref.node, "has_japanese": bool(JAPANESE.search(ref.text)),
                          "unused_marker": ref.text == "\u6b20\u756a"}
                         for ref in by_key[key]]
                for region, by_key in locales.items()
            }
            cues.append(cue)
        groups.append({"name": name, "event_rows": events, "cues": cues})
    result["groups"] = groups
    result["unmatched_caption_calls"] = (None if calls is None else
                                          {value: rows for value, rows in calls.items()
                                           if value not in indexed_groups})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("missions", nargs="+", metavar="MISSION")
    parser.add_argument("--output", type=Path, help="write a JSON audit to a new file")
    args = parser.parse_args()
    if any(not re.fullmatch(r"\d{4}", mission) for mission in args.missions):
        parser.error("Supply four-digit mission numbers")
    try:
        with args.archive.open("rb") as stream:
            archive = Archive(stream)
            reports = [inspect_mission(archive, mission) for mission in args.missions]
        for report in reports:
            groups = report["groups"]
            linked = sum(bool(group["event_rows"]) for group in groups)
            markers = [group for group in groups
                       if any(value["unused_marker"] for cue in group["cues"]
                              for values in cue["local_text"].values() for value in values)]
            called_markers = sum(bool(group["event_rows"]) for group in markers)
            print(f"{report['mission']}: {len(groups)} caption groups, {len(markers)} with unused markers")
            if report["event_member"]:
                print(f"  Mission event rows reference {linked} groups, {called_markers} with an unused marker")
            else:
                print("  Mission event package is empty")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as output:
                json.dump({"schema": 1, "missions": reports}, output, indent=2)
                output.write("\n")
    except (KeyError, OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
