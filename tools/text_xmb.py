"""Extract Japanese from XMB tables and relocate edited UTF-8 strings."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re
import struct

from arb import Archive


HEADER = struct.Struct(">4s9I")
NODE = struct.Struct(">HHI")
TEXT = 2
HASH = 3
VERSIONS = (0x01020001, 0x01030001, 0x01030005, 0x01040001, 0x01040005)
JAPANESE = re.compile(r"[\u3000-\u30ff\u3400-\u9fff\uff01-\uffef]")


@dataclass(frozen=True)
class StringRef:
    node: int
    value_offset: int
    key: str | None
    text: str


class Xmb:
    def __init__(self, data):
        self.data = data
        magic, version, nodes, count, keys, key_count, _, _, self.pool, self.string_count = HEADER.unpack_from(data)
        if magic != b"XMB\0" or version not in VERSIONS:
            raise ValueError("Unsupported XMB signature or version")
        if not HEADER.size <= nodes <= nodes + count * NODE.size <= keys <= len(data):
            raise ValueError("Invalid XMB table boundaries")
        if not keys + key_count * 4 <= (self.pool or len(data)) <= len(data):
            raise ValueError("XMB key table overlaps the string pool")
        self.strings = {}
        key = None
        for index in range(count):
            address = nodes + index * NODE.size
            _, kind, value = NODE.unpack_from(data, address)
            if kind == 1:
                key = None
            elif kind == HASH:
                key = f"{value:08x}"
            elif kind == TEXT:
                if not self.pool:
                    raise ValueError(f"String node {index} in an XMB without a string pool")
                start = self.pool + value
                end = data.find(b"\0", start)
                if end < 0:
                    raise ValueError(f"Node {index} has an unterminated string")
                self.strings[index] = StringRef(index, address + 4, key, data[start:end].decode("utf-8"))

    def relocate(self, translations):
        result = bytearray(self.data)
        offsets = {}
        for node, text in translations.items():
            ref = self.strings[node]
            if text == ref.text:
                continue
            if "\0" in text:
                raise ValueError(f"Embedded NUL in translation for node {node}")
            if text not in offsets:
                offsets[text] = len(result) - self.pool
                result.extend(text.encode("utf-8") + b"\0")
            struct.pack_into(">I", result, ref.value_offset, offsets[text])
        return bytes(result)

    def repack(self, translations):
        """Relocate strings in their original order with two-byte terminators."""
        if len(self.strings) != self.string_count or translations.keys() - self.strings.keys():
            raise ValueError("Packed XMB string count or translation nodes do not match")
        layout = sorted((struct.unpack_from(">I", self.data, ref.value_offset)[0], ref.node)
                        for ref in self.strings.values())
        result = bytearray(self.data[:self.pool])
        cursor = self.pool
        for offset, node in layout:
            ref = self.strings[node]
            original = ref.text.encode("utf-8") + b"\0\0"
            if self.pool + offset != cursor or self.data[cursor:cursor + len(original)] != original:
                raise ValueError(f"Unexpected packed XMB layout at node {node}")
            text = translations.get(node, ref.text)
            if "\0" in text:
                raise ValueError(f"Embedded NUL in translation for node {node}")
            struct.pack_into(">I", result, ref.value_offset, len(result) - self.pool)
            result.extend(text.encode("utf-8") + b"\0\0")
            cursor += len(original)
        if cursor != len(self.data):
            raise ValueError("Packed XMB pool does not cover the original payload")
        return bytes(result)


def catalog(archive):
    files = {}
    versions = Counter()
    for entry in archive.entries:
        if not entry.name.endswith(".xmb"):
            continue
        data = archive.read(entry)
        try:
            table = Xmb(data)
        except (ValueError, struct.error) as error:
            raise ValueError(f"{entry.path}: {error}") from error
        versions[data[4:8].hex()] += 1
        rows = []
        for ref in table.strings.values():
            if JAPANESE.search(ref.text):
                rows.append({"id": f"{entry.path}:{ref.node}", "node": ref.node, "key": ref.key, "jp": ref.text})
        if rows:
            files[entry.path] = rows
    return {"schema": 1, "versions": dict(versions), "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--write", action="store_true", help="write the catalog after checking the preview")
    args = parser.parse_args()
    try:
        with args.archive.open("rb") as stream:
            result = catalog(Archive(stream))
        files = result["files"]
        print(f"{sum(result['versions'].values())} XMB files parsed")
        print(f"{sum(map(len, files.values()))} Japanese strings in {len(files)} files")
        for name, rows in list(files.items())[:6]:
            print(f"{len(rows):5d} {name} (first ID {rows[0]['node']}, sample {ascii(rows[0]['jp'][:20])})")
        if args.output and args.write:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as out:
                json.dump(result, out, ensure_ascii=False, indent=2)
                out.write("\n")
    except (ValueError, OSError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
