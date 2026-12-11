"""Inspect virtual memory saved by the project RPCS3 0.0.43-20669 build."""

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import struct

from gdb_ps3 import integer


# RPCS3 commit 3707d20f, System.cpp and Emu/Memory/vm.cpp.
HEADER = struct.Struct("<8sBBQB")
VM_BLOCK = struct.Struct("<IIQ")
ALLOCATION = struct.Struct("<II")
PREALLOCATED = 0x20
PAGE_ALLOCATED = 0x80
LINE = 128
BITMAP_COVERAGE = 8 * LINE
PAGE = 4096
BIT_COUNTS = tuple(bin(value).count("1") for value in range(256))


@contextmanager
def state_stream(path):
    import zstandard

    with path.open("rb") as file:
        if file.peek(4)[:4] == b"\x28\xb5\x2f\xfd":
            with zstandard.ZstdDecompressor().stream_reader(file) as stream:
                yield stream
        else:
            yield file


def read_exact(stream, size):
    data = stream.read(size)
    if len(data) != size:
        raise ValueError(f"Truncated savestate at {stream.tell():#x}")
    return data


def skip(stream, size):
    target = stream.tell() + size
    if stream.seek(target) != target:
        raise ValueError("Truncated savestate")


def number(stream, size):
    return int.from_bytes(read_exact(stream, size), "little")


def string(stream):
    size = 0
    for shift in range(0, 28, 7):
        group = number(stream, 1)
        size |= (group & 0x7F) << shift
        if group < 0x80 and size <= 8192:
            return read_exact(stream, size).decode("utf-8")
        if group < 0x80:
            break
    raise ValueError("Invalid savestate string size")


def skip_tar(stream):
    size = number(stream, 8)
    if size % 512 or size > 0x100000000:
        raise ValueError("Invalid savestate archive size")
    skip(stream, size)


@dataclass(frozen=True)
class SparseMemory:
    bitmap: bytes
    offset: int
    size: int

    @classmethod
    def parse(cls, stream, size):
        if size <= 0 or size % PAGE or size > 0x100000000:
            raise ValueError(f"Invalid saved memory size {size:#x}")
        bitmap = read_exact(stream, size // BITMAP_COVERAGE)
        offset = stream.tell()
        skip(stream, sum(BIT_COUNTS[byte] for byte in bitmap) * LINE)
        return cls(bitmap, offset, size)

    def read(self, path, start, size):
        with state_stream(path) as stream:
            return self.read_at(stream, start, size)

    def read_at(self, stream, start, size):
        first = start // LINE
        last = (start + size + LINE - 1) // LINE
        bitmap_index, initial_bit = divmod(first, 8)
        preceding = self.bitmap[bitmap_index] & ((1 << initial_bit) - 1)
        prior_lines = sum(BIT_COUNTS[byte] for byte in self.bitmap[:bitmap_index]) + BIT_COUNTS[preceding]
        offset = self.offset + LINE * prior_lines
        buffer = bytearray((last - first) * LINE)
        distance = offset - stream.tell()
        if distance < 0:
            raise ValueError("Saved memory blobs are out of order")
        skip(stream, distance)
        for line in range(first, last):
            if self.bitmap[line // 8] & (1 << (line % 8)):
                dest = (line - first) * LINE
                buffer[dest:dest + LINE] = read_exact(stream, LINE)
        return buffer[start % LINE:start % LINE + size]


@dataclass(frozen=True)
class Region:
    address: int
    size: int
    memory: SparseMemory


def parse_state(path):
    with state_stream(path) as stream:
        magic, little, inspection, version_offset, inline_versions = HEADER.unpack(read_exact(stream, HEADER.size))
        if (magic, little, version_offset, inline_versions) != (b"RPCS3SAV", 1, HEADER.size, 1):
            raise ValueError("Expected a little-endian RPCS3 savestate with inline versions")
        versions = number(stream, 1)
        skip(stream, versions * 4)
        if number(stream, 1) != 1:
            raise ValueError("Savestate is missing its emulator build record")
        build, date, title, _note = (string(stream) for _ in range(4))
        if not build.startswith("0.0.43-20669-3707d20f "):
            raise ValueError(f"Unsupported savestate build {build}")
        if any(read_exact(stream, 32)):
            raise ValueError("Unknown savestate header extension")
        _boot, disc = string(stream), string(stream)
        skip(stream, 16)  # disc key field
        _game, hdd1 = string(stream), string(stream)
        if hdd1:
            skip_tar(stream)
        while string(stream):
            skip_tar(stream)
        if any(read_exact(stream, 32)):
            raise ValueError("Unknown savestate virtual memory extension")

        shared_count = number(stream, 8)
        if not 1 <= shared_count <= 65536:
            raise ValueError(f"Invalid shared memory count {shared_count}")
        shared = []
        for _ in range(shared_count):
            _flags, size = number(stream, 4), number(stream, 8)
            shared.append(SparseMemory.parse(stream, size))
        block_count = number(stream, 8)
        if not 1 <= block_count <= 65536:
            raise ValueError(f"Invalid virtual memory block count {block_count}")
        regions = []
        for _ in range(block_count):
            if not number(stream, 1):
                continue
            base, capacity, block_flags = VM_BLOCK.unpack(read_exact(stream, VM_BLOCK.size))
            while page_flags := number(stream, 1):
                address, size = ALLOCATION.unpack(read_exact(stream, ALLOCATION.size))
                if not page_flags & PAGE_ALLOCATED or not (base <= address < address + size <= base + capacity):
                    raise ValueError(f"Invalid saved allocation at {address:#x}")
                if block_flags & PREALLOCATED:
                    memory = SparseMemory.parse(stream, size)
                else:
                    index = number(stream, 8)
                    if index >= len(shared) or size > shared[index].size:
                        raise ValueError(f"Invalid shared memory index at {address:#x}")
                    memory = shared[index]
                regions.append(Region(address, size, memory))
        header = {"build": build, "date": date, "title": title, "disc": disc, "inspection": bool(inspection)}
        return header, sorted(regions, key=lambda region: region.address)


def read_memory(path, regions, address, size):
    if not 0 <= address < address + size <= 0x100000000:
        raise ValueError("Invalid PS3 address or length")
    data = bytearray()
    end = address + size
    for region in regions:
        if region.address <= address < region.address + region.size:
            length = min(end, region.address + region.size) - address
            data.extend(region.memory.read(path, address - region.address, length))
            address += length
            if address == end:
                return data
    raise ValueError(f"No saved allocation at {address:#x}. RPCS3 can omit pages copied from executable files.")


def find_memory(path, regions, needle, first, end, limit):
    if not needle or not 0 <= first < end <= 0x100000000 or limit < 1:
        raise ValueError("Invalid memory search pattern, bounds, or limit")
    grouped = {}
    for region in regions:
        if first < region.address + region.size and region.address < end:
            grouped.setdefault(region.memory.offset, []).append(region)
    hits = []
    with state_stream(path) as stream:
        for _offset, mapped in sorted(grouped.items()):
            blob = mapped[0].memory
            lower = min(max(first - region.address, 0) for region in mapped)
            upper = max(min(end - region.address, region.size) for region in mapped)
            buffer = blob.read_at(stream, lower, upper - lower)
            location = -1
            while (location := buffer.find(needle, location + 1)) != -1:
                displacement = lower + location
                for region in mapped:
                    address = region.address + displacement
                    stop = address + len(needle)
                    if first <= address and stop <= min(end, region.address + region.size):
                        hits.append(address)
                        if len(hits) >= limit:
                            return sorted(hits)
    return sorted(hits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--read", nargs=2, type=integer, metavar=("ADDRESS", "SIZE"))
    mode.add_argument("--find", help="find UTF-8 bytes within saved memory")
    parser.add_argument("--output", type=Path, help="save extracted bytes when used with --read")
    parser.add_argument("--bounds", nargs=2, type=integer, default=(0x10000, 0xC0000000), metavar=("START", "END"))
    parser.add_argument("--limit", type=int, default=16, help="maximum reported matches for --find")
    args = parser.parse_args()
    if args.output and not args.read:
        parser.error("--output requires --read")
    if args.read and args.read[1] > 256 and not args.output:
        parser.error("Supply --output for reads longer than 256 bytes")
    try:
        header, regions = parse_state(args.state)
        print(f"{header['disc']} {header['build']} {header['date']}")
        if args.read:
            data = read_memory(args.state, regions, *args.read)
            if args.output:
                with args.output.open("xb") as output:
                    output.write(data)
            else:
                print(data.hex(" "))
        elif args.find is not None:
            hits = find_memory(args.state, regions, args.find.encode("utf-8"), *args.bounds, args.limit)
            print(f"{len(hits)} saved-memory matches")
            for address in hits:
                print(f"{address:#010x}")
        else:
            for region in regions:
                print(f"{region.address:#010x} +{region.size:#010x}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
