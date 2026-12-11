"""Export between-mission dialogue in event order with portrait and voice cues."""

import argparse
from collections import defaultdict
from pathlib import Path
import json
import struct

from build_xmb import combined_translations
from captions import label_key
from review_slice import read_json
from text_xmb import HEADER, NODE, Xmb


TEXT_TABLE = "game/language/lang_file_jp01.xmb"


def scene_names(directory):
    names = {}
    for path in sorted(directory.glob("turn_event_*.xmb")):
        for ref in Xmb(path.read_bytes()).strings.values():
            if ref.text.startswith("Inter_mission_evt_"):
                key = label_key(ref.text)
                if names.setdefault(key, ref.text) != ref.text:
                    raise ValueError(f"Ambiguous intermission scene key {key}")
    return names


def event_rows(path, catalog, reviewed, names):
    payload = path.read_bytes()
    table = Xmb(payload)
    offset, count = HEADER.unpack_from(payload)[2:4]
    nodes = [NODE.unpack_from(payload, offset + index * NODE.size) for index in range(count)]
    if not nodes or nodes[0] != (0, 1, count - 1):
        raise ValueError("Unexpected intermission root record")

    catalog_by_key = defaultdict(list)
    for row in catalog[TEXT_TABLE]:
        catalog_by_key[row["key"]].append(row)

    scenes = []
    rows = []
    cursor = 1
    while cursor < count:
        tag, kind, value = nodes[cursor]
        if (tag, kind) == (1, 3):
            scene_key = f"{value:08x}"
            scenes.append(scene_key)
            portraits = {}
            previous_line = None
            cursor += 1
            continue

        end = cursor + 1 + value
        if not scenes or (tag, kind) != (2, 1) or not cursor + 1 < end <= count:
            raise ValueError(f"Unexpected intermission record at node {cursor}")
        cmd_tag, cmd_type, command = nodes[cursor + 1]
        if (cmd_tag, cmd_type) != (3, 4):
            raise ValueError(f"Missing intermission opcode at node {cursor}")
        fields = {(field_tag, field_type): (index, field_value)
                  for index, (field_tag, field_type, field_value)
                  in enumerate(nodes[cursor + 2:end], cursor + 2)}
        if command in (1, 2, 10):
            text_node, _ = fields[(6, 2)]
            cue = table.strings[text_node].text
            if command == 1:
                portraits[cue] = None
            elif command == 2:
                portraits.pop(cue, None)
            elif previous_line is not None:
                previous_line["voice_cues"].append(cue)
        elif command == 8:
            _, key_value = fields[(8, 3)]
            key = f"{key_value:08x}"
            matches = catalog_by_key[key]
            if len(matches) != 1:
                raise ValueError(f"Intermission text key {key} has {len(matches)} Japanese candidates")
            ref = matches[0]
            previous_line = {
                "scene": names.get(scene_key, scene_key),
                "scene_key": scene_key,
                "command_node": cursor,
                "id": ref["id"],
                "portrait_markers": list(portraits),
                "voice_cues": [],
                "jp": ref["jp"],
                "en": reviewed.get(TEXT_TABLE, {}).get(str(ref["node"])),
            }
            rows.append(previous_line)
        cursor = end
    return scenes, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, default=Path("work/source/text-assets/game/lua_data"))
    parser.add_argument("--catalog", type=Path, default=Path("work/source/xmb.json"))
    parser.add_argument("--reviewed", type=Path, nargs="+", default=[])
    parser.add_argument("--first", type=int, default=0, help="zero-based first dialogue position")
    parser.add_argument("--count", type=int, default=80)
    parser.add_argument("--output", type=Path, help="local output containing Japanese source text")
    args = parser.parse_args()
    try:
        names = scene_names(args.events)
        scenes, rows = event_rows(args.events / "intermission_event.xmb",
                                  read_json(args.catalog)["files"],
                                  combined_translations(args.reviewed), names)
        if not 0 <= args.first < len(rows) or args.count < 1:
            raise ValueError("Dialogue slice is outside the event table")
        end = min(args.first + args.count, len(rows))
        print(f"{len(scenes)} scene records, {len(rows)} text events, "
              f"{len({row['id'] for row in rows})} unique Japanese references")
        print(f"Rows {args.first}–{end - 1}: {rows[args.first]['scene']} through {rows[end - 1]['scene']}")
        if args.output:
            result = {"first": args.first, "before": rows[max(0, args.first - 2):args.first],
                      "slice": rows[args.first:end], "after": rows[end:end + 2]}
            with args.output.open("x", encoding="utf-8", newline="\n") as output:
                json.dump(result, output, indent=2, ensure_ascii=False)
                output.write("\n")
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
