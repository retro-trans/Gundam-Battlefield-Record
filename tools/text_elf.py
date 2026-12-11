"""Catalog Japanese byte strings in the PS3 executable's allocatable data sections."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct


ALLOCATABLE = 2
EXECUTABLE = 4
PROGBITS = 1
NUL_STRING = re.compile(rb"[^\0]{2,2048}(?=\0)")
JAPANESE_LETTER = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u3400-\u9fff\uff66-\uff9f]")


def sections(binary):
    if binary[:7] != b"\x7fELF\x02\x02\x01" or struct.unpack_from(">H", binary, 18)[0] != 21:
        raise ValueError("Expected a big-endian 64-bit PowerPC ELF")
    table = struct.unpack_from(">Q", binary, 40)[0]
    record_size, count = struct.unpack_from(">HH", binary, 58)
    if record_size != 64 or table + count * record_size > len(binary):
        raise ValueError("Invalid ELF section table")
    for index in range(count):
        offset = table + index * record_size
        _name, kind, flags, address, start, length, _link, _info, _alignment, _entries = struct.unpack_from(
            ">IIQQQQIIQQ", binary, offset)
        if kind == PROGBITS and flags & ALLOCATABLE and not flags & EXECUTABLE and length:
            if start + length > len(binary):
                raise ValueError(f"ELF section {index} extends beyond the file")
            yield index, address, start, length


def identify(raw, encodings):
    for encoding in encodings:
        try:
            value = raw.decode(encoding)
        except UnicodeDecodeError:
            continue
        if JAPANESE_LETTER.search(value) and all(ch.isprintable() or ch in "\r\n\t" for ch in value):
            return encoding, value
    return None


def scan(binary, encodings):
    rows = []
    for section, address, start, length in sections(binary):
        for match in NUL_STRING.finditer(binary, start, start + length):
            if match.start() > start and binary[match.start() - 1] != 0:
                continue
            raw = match[0]
            if raw.isascii():
                continue
            result = identify(raw, encodings)
            if result:
                encoding, value = result
                rows.append({"section": section, "offset": match.start(), "address": address + match.start() - start,
                             "bytes": len(raw), "encoding": encoding, "jp": value})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--cp932-candidates", action="store_true",
                        help="include CP932 candidates, which also match binary data")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.write and not args.output:
        parser.error("Provide an output under work/source")
    try:
        encodings = ("utf-8", "cp932") if args.cp932_candidates else ("utf-8",)
        rows = scan(args.elf.read_bytes(), encodings)
        counts = Counter(row["encoding"] for row in rows)
        print(f"{len(rows)} Japanese byte-string candidates {dict(counts)}")
        for row in sorted(rows, key=lambda item: item["bytes"], reverse=True)[:10]:
            print(f"{row['address']:#010x} {row['bytes']:4d} {row['encoding']:5} {ascii(row['jp'][:72])}")
        if args.write:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as output:
                json.dump(rows, output, ensure_ascii=False, indent=2)
                output.write("\n")
    except (OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
