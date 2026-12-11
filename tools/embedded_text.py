"""Inventory Japanese text in nested Gundam Senki packages and data CSVs."""

import argparse
from collections import Counter
import csv
import io
import json
from pathlib import Path, PurePosixPath
import struct

from arb import Archive
from text_lua import decode_text, fpk_entries
from text_xmb import JAPANESE, Xmb


PACKAGES = {".arb", ".bpk", ".fpk"}
TEXT_ASSETS = {".csv", ".xmb"}


def suffix(path):
    return PurePosixPath(path).suffix.lower()


def archive_members(archive, kinds):
    for entry in archive.entries:
        if entry.size and suffix(entry.path) in kinds:
            yield entry.path, archive.read(entry)


def csv_text(data):
    decoded, encoding = decode_text(bytes(data))
    if encoding is None:
        raise ValueError("Unsupported CSV text encoding")
    if decoded.startswith("\ufeff"):
        decoded, encoding = decoded[1:], "utf-8-sig"
    rows = csv.reader(io.StringIO(decoded, newline=""))
    return encoding, [
        {"row": ordinal, "column": col, "jp": value}
        for ordinal, row in enumerate(rows, 1)
        for col, value in enumerate(row, 1)
        if JAPANESE.search(value)
    ]


def inspect_asset(data, path, inventory, files):
    kind = suffix(path[-1])
    identifier = " :: ".join(path)
    try:
        if kind in PACKAGES:
            members = (archive_members(Archive(io.BytesIO(data)), PACKAGES | TEXT_ASSETS) if kind == ".arb"
                       else fpk_entries(data))
            inventory[kind] += 1
            for name, member in members:
                if member and suffix(name) in PACKAGES | TEXT_ASSETS:
                    inspect_asset(member, (*path, name), inventory, files)
        elif kind == ".xmb":
            inventory[kind] += 1
            rows = [{"node": ref.node, "key": ref.key, "jp": ref.text}
                    for ref in Xmb(bytes(data)).strings.values() if JAPANESE.search(ref.text)]
            if rows:
                files[identifier] = {"format": "XMB", "strings": rows}
        elif kind == ".csv":
            inventory[kind] += 1
            encoding, rows = csv_text(data)
            if rows:
                files[identifier] = {"format": "CSV", "encoding": encoding, "strings": rows}
    except AssetError:
        raise
    except (ValueError, struct.error, csv.Error) as error:
        raise AssetError(f"{identifier}: {error}") from error


class AssetError(ValueError):
    """A declared text or package asset did not parse."""


def catalog(archive):
    inventory = Counter()
    files = {}
    for name, data in archive_members(archive, PACKAGES | {".csv"}):
        inspect_asset(data, (name,), inventory, files)
    empty_packages = sum(entry.size == 0 and suffix(entry.path) in PACKAGES for entry in archive.entries)
    return {"schema": 1, "assets_scanned": dict(sorted(inventory.items())),
            "empty_root_packages": empty_packages, "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--write", action="store_true", help="write Japanese matches to a local report")
    args = parser.parse_args()
    if args.write and not args.output:
        parser.error("--write requires --output")
    try:
        with args.archive.open("rb") as stream:
            result = catalog(Archive(stream))
        print("Scanned " + ", ".join(f"{count:,} {kind[1:].upper()}"
                                     for kind, count in result["assets_scanned"].items()))
        print(f"Skipped {result['empty_root_packages']} empty root packages")
        for path, asset in result["files"].items():
            print(f"{len(asset['strings']):5d} {path}")
        if args.write:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(result, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
    except (OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
