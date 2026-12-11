"""Read and rebuild Gundam Senki's big-endian BfPk archives."""

import argparse
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path
import shutil
import struct


HEADER = struct.Struct(">4sHHHHI")
RECORD = struct.Struct(">IIIHHB")
SECTOR = 0x800
ENTRY_ALIGNMENT = 0x10


def align(offset, boundary):
    return (offset + boundary - 1) & -boundary


@dataclass(frozen=True)
class Entry:
    name: str
    offset: int
    size: int
    record: int

    @property
    def path(self):
        return self.name.replace("//", "/")


class Archive:
    def __init__(self, stream):
        self.stream = stream
        stream.seek(0, 2)
        self.size = stream.tell()
        stream.seek(0)
        magic, bom, _, count, version, records = HEADER.unpack(stream.read(HEADER.size))
        if (magic, bom, version, records) != (b"BfPk", 0xFEFF, 0x111, HEADER.size << 16):
            raise ValueError("Unsupported BfPk header")

        self.entries = []
        for _ in range(count):
            start = stream.tell()
            offset, size, _, record_size, name_size, _ = RECORD.unpack(stream.read(RECORD.size))
            if not 0 < name_size <= record_size - RECORD.size or record_size % 4:
                raise ValueError(f"Invalid BfPk record at {start:#x}")
            name = stream.read(name_size).decode("ascii")
            self.entries.append(Entry(name, offset, size, start))
            stream.seek(start + record_size)

        self.data_start = align(stream.tell() + 8 * count, SECTOR)
        for entry in self.entries:
            if self.data_start + entry.offset + entry.size > self.size:
                raise ValueError(f"Truncated BfPk entry {entry.name!r}")
        self.by_path = {entry.path: entry for entry in self.entries}
        if len(self.by_path) != len(self.entries):
            raise ValueError("Duplicate BfPk path after normalizing separators")

    def read(self, entry):
        self.stream.seek(self.data_start + entry.offset)
        return self.stream.read(entry.size)

    def extract(self, entry, root):
        parts = entry.path.split("/")
        if any(not part or part in (".", "..") or ":" in part or "\\" in part for part in parts):
            raise ValueError(f"Unsafe BfPk path {entry.name!r}")
        destination = root.joinpath(*parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        self.stream.seek(self.data_start + entry.offset)
        remaining = entry.size
        with destination.open("xb") as out:
            while remaining:
                chunk = self.stream.read(min(remaining, 8 * 1024 * 1024))
                if not chunk:
                    raise ValueError(f"Truncated BfPk entry {entry.name!r}")
                out.write(chunk)
                remaining -= len(chunk)

    def write_relocated(self, destination, replacements):
        """Append changed payloads. Preserve pathname, lookup table, and untouched offsets."""
        cursor = self.size
        layout = []
        for name, payload in replacements.items():
            entry = self.by_path[name]
            cursor = align(cursor, ENTRY_ALIGNMENT)
            if cursor - self.data_start + len(payload) > 0xFFFFFFFF:
                raise ValueError(f"Replacement exceeds archive offset range: {entry.name}")
            layout.append((entry, cursor, payload))
            cursor += len(payload)
        self.stream.seek(0)
        shutil.copyfileobj(self.stream, destination, 8 * 1024 * 1024)
        for entry, offset, payload in layout:
            destination.seek(0, 2)
            destination.write(bytes(offset - destination.tell()))
            destination.write(payload)
            destination.seek(entry.record)
            destination.write(struct.pack(">II", offset - self.data_start, len(payload)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--include", action="append", default=[], metavar="GLOB")
    parser.add_argument("--extract", type=Path, metavar="DIRECTORY")
    parser.add_argument("--write", action="store_true", help="perform extraction after reviewing the inventory")
    args = parser.parse_args()
    try:
        with args.archive.open("rb") as stream:
            archive = Archive(stream)
            selected = [entry for entry in archive.entries
                        if not args.include or any(fnmatchcase(entry.path, pattern) for pattern in args.include)]
            if not selected:
                raise ValueError("No archive entries match the selection")
            print(f"{len(selected)} of {len(archive.entries)} entries, data starts at {archive.data_start:#x}")
            for entry in selected[:12]:
                print(f"{entry.offset:#010x} {entry.size:10d} {entry.path}")
            if args.extract and args.write:
                args.extract.mkdir(parents=True, exist_ok=False)
                for entry in selected:
                    archive.extract(entry, args.extract)
    except (ValueError, OSError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
