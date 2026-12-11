"""Find Japanese Lua 5.1 string constants inside the game's ARB and FPK files."""

import argparse
from collections import Counter
import json
from pathlib import Path
import struct

from arb import Archive
from text_xmb import JAPANESE


FPK_HEADER = struct.Struct(">4sIII")
FPK_RECORD = struct.Struct(">64s4I")
LUA_HEADER = b"\x1bLua\x51\0\0\x04\x04\x04\x08\0"


def fpk_entries(data):
    magic, count, records, base = FPK_HEADER.unpack_from(data)
    if magic != b"FPK\0" or not FPK_HEADER.size <= records <= records + count * FPK_RECORD.size <= base <= len(data):
        raise ValueError("Invalid FPK index")
    for i in range(count):
        raw_name, offset, size, padded, _ = FPK_RECORD.unpack_from(data, records + i * FPK_RECORD.size)
        if size > padded or base + offset + padded > len(data):
            raise ValueError(f"Invalid FPK entry {i}")
        name = raw_name.split(b"\0", 1)[0].decode("ascii")
        yield name, memoryview(data)[base + offset:base + offset + size]


class LuaChunk:
    def __init__(self, data):
        if data[:len(LUA_HEADER)] != LUA_HEADER:
            raise ValueError("Unsupported Lua machine format")
        self.data = data
        self.cursor = len(LUA_HEADER)
        self.constants = []
        self.prototype(())
        if self.cursor != len(data):
            raise ValueError(f"Unconsumed data at {self.cursor:#x}")

    def read(self, length):
        start = self.cursor
        self.cursor += length
        if self.cursor > len(self.data):
            raise ValueError(f"Truncated Lua chunk at {start:#x}")
        return self.data[start:self.cursor]

    def integer(self):
        return int.from_bytes(self.read(4), "big")

    def string(self):
        data = bytes(self.read(self.integer()))
        if data and not data.endswith(b"\0"):
            raise ValueError("Unterminated Lua string")
        return data[:-1]

    def prototype(self, path):
        self.string()
        self.read(12)
        self.read(4 * self.integer())
        for i in range(self.integer()):
            kind = self.read(1)[0]
            if kind == 1:
                self.read(1)
            elif kind == 3:
                self.read(8)
            elif kind == 4:
                offset = self.cursor
                self.constants.append((path, i, offset, self.string()))
            elif kind != 0:
                raise ValueError(f"Unknown Lua constant type {kind}")
        for i in range(self.integer()):
            self.prototype(path + (i,))
        self.read(4 * self.integer())
        for _ in range(self.integer()):
            self.string()
            self.read(8)
        for _ in range(self.integer()):
            self.string()


def decode_text(raw):
    for encoding in ("utf-8", "cp932"):
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    return "", None


def collect(arb_path):
    scripts = 0
    files = {}
    with arb_path.open("rb") as stream:
        archive = Archive(stream)
        for entry in archive.entries:
            if not entry.path.endswith(".fpk") or not any(part.startswith("lua") for part in entry.path.split("/")):
                continue
            for member, data in fpk_entries(archive.read(entry)):
                if not member.endswith(".lua"):
                    continue
                scripts += 1
                asset = f"{entry.path}/{member}"
                try:
                    chunk = LuaChunk(data)
                except ValueError as error:
                    raise ValueError(f"{asset}: {error}") from error
                rows = []
                for prototype, index, offset, raw in chunk.constants:
                    value, encoding = decode_text(raw)
                    if JAPANESE.search(value):
                        rows.append({"prototype": prototype, "constant": index, "offset": offset,
                                     "encoding": encoding, "jp": value})
                if rows:
                    files[asset] = rows
    return scripts, files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, nargs="+")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = {}
    for archive in args.archives:
        try:
            scripts, files = collect(archive)
        except (ValueError, OSError, struct.error) as error:
            parser.exit(1, f"{error}\n")
        result[archive.name] = files
        print(f"{archive.name}: {scripts} scripts parsed, {sum(map(len, files.values()))} Japanese constants in {len(files)} scripts")
        counts = Counter(row["encoding"] for rows in files.values() for row in rows)
        print("Encodings", dict(counts))
        for asset, rows in list(files.items())[:3]:
            print(f"{len(rows):4d} {asset}: {ascii(rows[0]['jp'][:24])}")
    if args.output and args.write:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            json.dump(result, output, ensure_ascii=False, indent=2)
            output.write("\n")


if __name__ == "__main__":
    main()
