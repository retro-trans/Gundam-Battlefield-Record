"""Identify and inventory a PS3 game image without extracting or changing it."""

import argparse
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path
import re
import struct


SECTOR_SIZE = 2048


@dataclass(frozen=True)
class DiscEntry:
    path: str
    sector: int
    size: int
    directory: bool
    continued: bool


def read_extent(image, sector, size):
    image.seek(sector * SECTOR_SIZE)
    data = image.read(size)
    if len(data) != size:
        raise ValueError(f"Truncated extent at sector {sector}")
    return data


def decode_record(record, path):
    sector, size = struct.unpack_from("<I4xI", record, 2)
    return DiscEntry(path, sector, size, bool(record[25] & 2), bool(record[25] & 0x80))


def directory_entries(image, directory, encoding="ascii"):
    for entry, _ in directory_records(image, directory, encoding):
        yield entry


def directory_records(image, directory, encoding="ascii"):
    """Yield each named entry and its record's absolute byte offset."""
    data = read_extent(image, directory.sector, directory.size)
    offset = 0
    while offset < len(data):
        length = data[offset]
        if length == 0:
            offset = (offset // SECTOR_SIZE + 1) * SECTOR_SIZE
            continue
        record_offset = offset
        record = data[offset:offset + length]
        offset += length
        if len(record) < 34 or 33 + record[32] > len(record):
            raise ValueError(f"Invalid directory record in /{directory.path}")
        identifier = record[33:33 + record[32]]
        if identifier in (b"\x00", b"\x01"):
            continue
        name = identifier.decode(encoding).split(";", 1)[0]
        path = f"{directory.path}/{name}" if directory.path else name
        yield decode_record(record, path), directory.sector * SECTOR_SIZE + record_offset


def walk(image, directory, encoding="ascii"):
    for entry in directory_entries(image, directory, encoding):
        if entry.directory:
            yield from walk(image, entry, encoding)
        else:
            yield entry


def volume_root(image):
    primary = read_extent(image, 16, SECTOR_SIZE)
    if primary[:7] != b"\x01CD001\x01":
        raise ValueError("Expected an ISO 9660 primary volume descriptor at sector 16")
    for sector in range(17, 32):
        descriptor = read_extent(image, sector, SECTOR_SIZE)
        if descriptor[1:7] != b"CD001\x01" or descriptor[0] == 255:
            break
        if descriptor[0] == 2 and descriptor[88:91] in (b"%/@", b"%/C", b"%/E"):
            return decode_record(descriptor[156:190], ""), "utf-16-be"
    return decode_record(primary[156:190], ""), "ascii"


def logical_files(entries):
    extents = []
    for entry in entries:
        if extents and extents[0].path != entry.path:
            raise ValueError(f"Missing final extent of {extents[0].path}")
        extents.append(entry)
        if not entry.continued:
            yield entry.path, tuple(extents)
            extents.clear()
    if extents:
        raise ValueError(f"Missing final extent of {extents[0].path}")


def extract_file(image, extents, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    with partial.open("xb") as out:
        try:
            for extent in extents:
                image.seek(extent.sector * SECTOR_SIZE)
                remaining = extent.size
                while remaining:
                    chunk = image.read(min(remaining, 8 * 1024 * 1024))
                    if not chunk:
                        raise ValueError(f"Truncated extent of {extent.path}")
                    out.write(chunk)
                    remaining -= len(chunk)
        except BaseException:
            out.close()
            partial.unlink()
            raise
    partial.rename(destination)


def sfo_text_fields(data):
    if not data.startswith(b"\x00PSF"):
        raise ValueError("PARAM.SFO is unavailable as plaintext in this image")
    keys, values, count = struct.unpack_from("<III", data, 8)
    if not 20 + count * 16 <= keys <= values <= len(data):
        raise ValueError("Invalid PARAM.SFO table bounds")
    for index in range(count):
        entry = 20 + index * 16
        key, encoding, length, capacity, value = struct.unpack_from("<HHIII", data, entry)
        if encoding != 0x0204:
            continue
        key_start = keys + key
        name = data[key_start:data.index(b"\x00", key_start, values)].decode("ascii")
        value_start = values + value
        if not 0 < length <= capacity <= len(data) - value_start:
            raise ValueError(f"Invalid PARAM.SFO value bounds for {name}")
        yield name, entry, value_start, length, capacity


def read_sfo(data):
    fields = {}
    for name, _entry, start, length, _capacity in sfo_text_fields(data):
        fields[name] = data[start:start + length].rstrip(b"\x00").decode("utf-8")
    return fields


def replace_sfo_text(data, replacements):
    output = bytearray(data)
    pending = set(replacements)
    for name, entry, start, _length, capacity in sfo_text_fields(data):
        if name not in pending:
            continue
        value = replacements[name]
        encoded = value.encode("utf-8") + b"\0"
        if "\0" in value or len(encoded) > capacity:
            raise ValueError(f"Invalid value or insufficient PARAM.SFO allocation for {name}")
        struct.pack_into("<I", output, entry + 4, len(encoded))
        output[start:start + capacity] = encoded.ljust(capacity, b"\0")
        pending.remove(name)
    if pending:
        raise ValueError(f"Missing PARAM.SFO text fields {', '.join(sorted(pending))}")
    return bytes(output)


def canonical_id(value):
    return value.upper().replace("-", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--expect", metavar="TITLE-ID", help="fail if the title ID differs")
    parser.add_argument("--list", action="store_true", help="list ISO 9660 paths and extents")
    parser.add_argument("--extract", type=Path, metavar="DIRECTORY", help="extract selected files into a new directory")
    parser.add_argument("--include", action="append", default=[], metavar="GLOB", help="select paths to list or extract")
    parser.add_argument("--write", action="store_true", help="perform extraction after reviewing the inventory")
    args = parser.parse_args()
    try:
        with args.image.open("rb") as image:
            root, encoding = volume_root(image)
            game = next((e for e in directory_entries(image, root, encoding) if e.path == "PS3_GAME" and e.directory), None)
            if game is None:
                raise ValueError("PS3_GAME directory is missing")
            sfo = next((e for e in directory_entries(image, game, encoding) if e.path == "PS3_GAME/PARAM.SFO"), None)
            if sfo is None:
                raise ValueError("PS3_GAME/PARAM.SFO is missing")
            fields = read_sfo(read_extent(image, sfo.sector, sfo.size))
            title_id = canonical_id(fields.get("TITLE_ID", ""))
            if not re.fullmatch(r"[A-Z]{4}[0-9]{5}", title_id):
                raise ValueError("PARAM.SFO has no valid TITLE_ID")
            if args.expect and title_id != canonical_id(args.expect):
                raise ValueError(f"Expected {canonical_id(args.expect)}, found {title_id}")
            print(f"{title_id}\t{fields.get('APP_VER', '')}\t{ascii(fields.get('TITLE', ''))}")
            if args.list or args.extract:
                files = [(path, extents) for path, extents in logical_files(walk(image, root, encoding))
                         if not args.include or any(fnmatchcase(path, pattern) for pattern in args.include)]
                if not files:
                    raise ValueError("No paths match the selection")
                for path, extents in files:
                    for entry in extents:
                        print(f"{entry.sector}\t{entry.size}\t{path}")
                if args.extract and args.write:
                    args.extract.mkdir(parents=True, exist_ok=False)
                    for path, extents in files:
                        parts = path.split("/")
                        if any(not part or part in (".", "..") or ":" in part or "\\" in part for part in parts):
                            raise ValueError(f"Unsafe ISO path {path!r}")
                        extract_file(image, extents, args.extract.joinpath(*parts))
    except (OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
