"""Inventory timed CAP events without making assumptions about their XMB keys."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import struct

from arb import Archive
from text_xmb import Xmb


HEADER = struct.Struct(">4s9I")
GROUP = struct.Struct(">16s5I")
CUE_SIZE = 60


def label_key(label):
    value = 0x811C9DC5
    for byte in label.encode("ascii"):
        value = ((value * 0x01000193) ^ byte) & 0xFFFFFFFF
    return f"{value:08x}"


def ascii_field(data):
    return data.split(b"\0", 1)[0].decode("ascii")


def parse(data):
    magic, version, groups, cues, _, _, group_base, cue_base, lookup, end = HEADER.unpack_from(data)
    if (magic, version, group_base) != (b"CAP\0", 0x01000001, HEADER.size):
        raise ValueError("Unsupported CAP header")
    if cue_base != group_base + groups * GROUP.size or lookup != cue_base + cues * CUE_SIZE or not lookup <= end <= len(data):
        raise ValueError("Unexpected CAP table layout")
    records = []
    for i in range(groups):
        name, key, count, first, _, _ = GROUP.unpack_from(data, group_base + GROUP.size * i)
        if first + count > cues:
            raise ValueError(f"CAP group {i} extends outside cue table")
        group = ascii_field(name)
        records.append({"group": group, "key": f"{key:08x}", "cues": list(range(first, first + count))})
    lines = []
    for i in range(cues):
        pos = cue_base + i * CUE_SIZE
        label = ascii_field(data[pos:pos + 20])
        duration = struct.unpack_from(">f", data, pos + 32)[0]
        hint = ascii_field(data[pos + 28:pos + 32])
        lines.append({"index": i, "label": label, "timing_value": duration, "table_hint": hint})
    return {"groups": records, "cues": lines}


def match_text(files, source_catalog):
    by_key = defaultdict(list)
    for path, rows in source_catalog["files"].items():
        if Path(path).name.startswith("lang_file_jp"):
            for row in rows:
                by_key[row["key"]].append(row)
    totals = Counter()
    for cap in files.values():
        for cue in cap["cues"]:
            hits = by_key[label_key(cue["label"])]
            distinct = {row["jp"] for row in hits}
            state = "unique" if len(hits) == 1 else "same_text" if len(distinct) == 1 else "ambiguous" if hits else "no_japanese_match"
            cue["text_match"] = state
            cue["text_ids"] = [row["id"] for row in hits]
            totals[state] += 1
    return totals


def resolve_uncataloged_cues(files, archive):
    unresolved = defaultdict(list)
    for cap in files.values():
        for cue in cap["cues"]:
            if cue["text_match"] == "no_japanese_match":
                unresolved[label_key(cue["label"])].append(cue)

    readings = defaultdict(list)
    if unresolved:
        for entry in archive.entries:
            if not (Path(entry.path).name.startswith("lang_file_jp") and entry.path.endswith(".xmb")):
                continue
            for ref in Xmb(archive.read(entry)).strings.values():
                if ref.key in unresolved:
                    readings[ref.key].append({"id": f"{entry.path}:{ref.node}", "jp": ref.text, "en": None})

    totals = Counter()
    for key, cues in unresolved.items():
        matches = readings.get(key, [])
        state = "outside_japanese_catalog" if matches else "no_xmb_match"
        for cue in cues:
            cue["text_match"] = state
            cue["uncataloged_readings"] = matches
        totals[state] += len(cues)
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--catalog", type=Path, help="attach XMB string IDs from a Japanese text catalog")
    parser.add_argument("--archive", type=Path, help="check uncataloged cues against the original game.arb")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.archive and not args.catalog:
        parser.error("Provide --catalog when using --archive")
    files = {}
    totals = Counter()
    for path in sorted(args.directory.glob("*.cap")):
        try:
            value = parse(path.read_bytes())
        except (OSError, ValueError, struct.error) as error:
            parser.exit(1, f"{path.name}: {error}\n")
        files[path.name] = value
        totals.update({name: len(rows) for name, rows in value.items()})
    if not files:
        parser.error("No CAP files found")
    print(f"{len(files)} CAP files, {totals['groups']} groups, {totals['cues']} cues")
    if args.catalog:
        try:
            matches = match_text(files, json.loads(args.catalog.read_text(encoding="utf-8")))
            if args.archive:
                with args.archive.open("rb") as stream:
                    matches.update(resolve_uncataloged_cues(files, Archive(stream)))
                matches.pop("no_japanese_match", None)
        except (KeyError, OSError, ValueError, struct.error) as error:
            parser.exit(1, f"{error}\n")
        print("Text links", dict(matches))
    for name, record in list(files.items())[:3]:
        print(name, record["groups"][:1], record["cues"][:1])
    if args.output and args.write:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            json.dump(files, output, ensure_ascii=True, indent=2, allow_nan=False)
            output.write("\n")


if __name__ == "__main__":
    main()
