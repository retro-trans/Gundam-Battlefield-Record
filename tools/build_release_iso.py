"""Generate a stock-ISO xdelta for a verified Battlefield Record disc folder."""

import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from movie_delta import VCDIFF_HEADER, window
from ps3_disc import SECTOR_SIZE, decode_record, directory_records, read_extent, read_sfo


TITLE_ID = "BLJS10050"
UDF_TYPES = {b"BEA01", b"NSR02", b"NSR03", b"TEA01"}
JOLIET = {b"%/@", b"%/C", b"%/E"}
BLOCK = 4 * 1024 * 1024
SUB_BLOCK = 64 * 1024
REPLACEMENTS = (
    "PS3_GAME/ICON0.PNG",
    "PS3_GAME/PARAM.SFO",
    "PS3_GAME/PIC0.PNG",
    "PS3_GAME/PIC2.PNG",
    "PS3_GAME/USRDIR/EBOOT.BIN",
    "PS3_GAME/USRDIR/cache_info/icon0.png",
    "PS3_GAME/USRDIR/game.arb",
)


@dataclass(frozen=True)
class Run:
    offset: int
    size: int
    payload: object
    payload_offset: int = 0
    source_offset: int = 0
    source_size: int = 0


def aligned(size):
    return -(-size // SECTOR_SIZE) * SECTOR_SIZE


def both(value):
    return struct.pack("<I", value) + struct.pack(">I", value)


def directory_map(image, descriptor, encoding):
    entries = {}
    protected = []
    stack = [decode_record(descriptor[156:190], "")]
    seen = set()
    for offset, order in ((140, "<"), (144, "<"), (148, ">"), (152, ">")):
        sector, = struct.unpack_from(order + "I", descriptor, offset)
        length, = struct.unpack_from("<I", descriptor, 132)
        if sector:
            protected.append((sector * SECTOR_SIZE, sector * SECTOR_SIZE + aligned(length)))
    while stack:
        directory = stack.pop()
        if directory.sector in seen:
            raise ValueError("Repeated ISO directory extent")
        seen.add(directory.sector)
        protected.append((directory.sector * SECTOR_SIZE,
                          directory.sector * SECTOR_SIZE + aligned(directory.size)))
        for entry, position in directory_records(image, directory, encoding):
            if entry.directory:
                stack.append(entry)
            else:
                entries.setdefault(entry.path.upper(), []).append((entry, position))
                protected.append((entry.sector * SECTOR_SIZE, entry.sector * SECTOR_SIZE + aligned(entry.size)))
    return entries, protected


def disc_trees(image):
    trees = {}
    protected = []
    for sector in range(16, 64):
        desc = read_extent(image, sector, SECTOR_SIZE)
        if desc[1:7] != b"CD001\x01":
            raise ValueError("Invalid ISO volume descriptor")
        if desc[0] == 255:
            break
        if desc[0] == 1 or desc[0] == 2 and desc[88:91] in JOLIET:
            encoding = "ascii" if desc[0] == 1 else "utf-16-be"
            entries, extents = directory_map(image, desc, encoding)
            trees[encoding] = (sector, entries)
            protected.extend(extents)
    else:
        raise ValueError("Missing volume descriptor terminator")
    if trees.keys() != {"ascii", "utf-16-be"}:
        raise ValueError("Expected a primary and a Joliet tree")
    return trees, protected, sector + 1


def udf_sectors(image, start, sectors, protected):
    found = set()
    for sector in range(start, start + 16):
        if read_extent(image, sector, 6)[1:6] not in UDF_TYPES:
            break
        found.add(sector)
    for sector in (256, sectors - 256, sectors - 1):
        tag = read_extent(image, sector, 32)
        if tag[:2] == b"\x02\0":
            found.add(sector)
            for offset in (16, 24):
                size, location = struct.unpack_from("<II", tag, offset)
                end = location + aligned(size) // SECTOR_SIZE
                if end > sectors or size > 1024 * 1024:
                    raise ValueError("Invalid UDF descriptor sequence")
                found.update(range(location, end))
    if any(start <= sector * SECTOR_SIZE < end for sector in found for start, end in protected):
        raise ValueError("UDF descriptors overlap visible ISO files")
    return found


def contents(image, disc, stock_size):
    trees, protected, udf_start = disc_trees(image)
    _, joliet = trees["utf-16-be"]
    sfo, _ = joliet["PS3_GAME/PARAM.SFO"][0]
    original_sfo = read_sfo(read_extent(image, sfo.sector, sfo.size))
    patched_sfo = read_sfo((disc / "PS3_GAME/PARAM.SFO").read_bytes())
    for fields in (original_sfo, patched_sfo):
        if (fields["TITLE_ID"].replace("-", ""), fields["APP_VER"]) != (TITLE_ID, "01.00"):
            raise ValueError("Expected the BLJS-10050 01.00 source and build")

    empty = bytes(SECTOR_SIZE)
    runs = [Run(sector * SECTOR_SIZE, SECTOR_SIZE, empty)
            for sector in udf_sectors(image, udf_start, stock_size // SECTOR_SIZE, protected)]
    cursor = stock_size
    for name in REPLACEMENTS:
        patch = disc / name
        size = patch.stat().st_size
        primary = trees["ascii"][1][name.upper()]
        secondary = joliet[name.upper()]
        old_extents = [(e.sector, e.size, e.continued) for e, _ in secondary]
        if old_extents != [(e.sector, e.size, e.continued) for e, _ in primary]:
            raise ValueError(f"The source trees disagree about {name}")
        if size == 0 or size >= 2 ** 32:
            raise ValueError(f"Unsupported patched file length for {name}")
        offset = 0
        for index, (sector, old_size, continued) in enumerate(old_extents):
            if continued != (index < len(old_extents) - 1):
                raise ValueError(f"Malformed extent flags for {name}")
            length = old_size if continued else size - offset
            if not 0 < length <= size - offset:
                raise ValueError(f"New file is too short for the existing extents of {name}")
            source_offset = sector * SECTOR_SIZE
            destination = source_offset
            if length > aligned(old_size):
                destination = cursor
                cursor += aligned(length)
                padding = aligned(length) - length
                if padding:
                    runs.append(Run(destination + length, padding, empty[:padding]))
            if length != old_size or destination != source_offset:
                record = both(destination // SECTOR_SIZE) + both(length)
                for tree in (primary, secondary):
                    runs.append(Run(tree[index][1] + 2, len(record), record))
            runs.append(Run(destination, length, patch, offset, source_offset, min(old_size, length)))
            offset += length

    sectors = cursor // SECTOR_SIZE
    padded_sectors = ((sectors + 31) // 32 + 1) * 32
    padding = (padded_sectors - sectors) * SECTOR_SIZE
    runs.append(Run(cursor, padding, bytes(padding)))
    system = bytearray(16 * SECTOR_SIZE)
    struct.pack_into(">IIII", system, 0, 1, 0, 0, padded_sectors - 1)
    system[SECTOR_SIZE:SECTOR_SIZE + 12] = b"PlayStation3"
    system[SECTOR_SIZE + 16:SECTOR_SIZE + 48] = b"BLJS-10050".ljust(32, b" ")
    runs.append(Run(0, len(system), bytes(system)))
    for sector, _ in trees.values():
        size = both(padded_sectors)
        runs.append(Run(sector * SECTOR_SIZE + 80, len(size), size))
    return sorted(runs, key=lambda run: run.offset)


def delta(source, target, runs):
    def copy(start, length):
        while length:
            count = min(length, BLOCK)
            source.seek(start)
            emit(source.read(count), start)
            start += count
            length -= count

    def emit(data, reference=None):
        nonlocal size
        if not data:
            raise ValueError("Unexpected end of file")
        checksum.update(data)
        size += len(data)
        window(target, data, reference)

    checksum = sha256()
    size = 0
    target.write(VCDIFF_HEADER)
    for run in runs:
        if size > run.offset:
            raise ValueError(f"Disc edits overlap at {run.offset:#x}")
        copy(size, run.offset - size)
        if isinstance(run.payload, bytes):
            emit(run.payload)
            continue
        with run.payload.open("rb") as file:
            file.seek(run.payload_offset)
            for pos in range(0, run.size, BLOCK):
                count = min(BLOCK, run.size - pos)
                content = file.read(count)
                if len(content) != count:
                    raise ValueError(f"Short build file {run.payload}")
                reference = run.source_offset + pos
                comparable = max(0, min(count, run.source_size - pos))
                if comparable:
                    source.seek(reference)
                stock = source.read(comparable) if comparable else b""
                if stock == content:
                    emit(content, reference)
                elif not stock:
                    emit(content)
                else:
                    for start in range(0, count, SUB_BLOCK):
                        piece = content[start:start + SUB_BLOCK]
                        emit(piece, reference + start if stock[start:start + len(piece)] == piece else None)
    return {"target_bytes": size, "target_sha256": checksum.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="original decrypted BLJS-10050 ISO")
    parser.add_argument("disc", type=Path, help="verified BLJS10050 build directory containing PS3_GAME")
    parser.add_argument("patch", type=Path, help="new xdelta file")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        if args.patch.exists() or args.source.stat().st_size % SECTOR_SIZE:
            raise ValueError("Supply a sector-aligned source ISO and a new patch path")
        with args.source.open("rb") as source:
            runs = contents(source, args.disc, args.source.stat().st_size)
            print(f"{len(REPLACEMENTS)} changed files in the primary and Joliet trees", flush=True)
            if args.write:
                args.patch.parent.mkdir(parents=True, exist_ok=True)
                with TemporaryDirectory(dir=args.patch.parent) as temp:
                    patch = Path(temp) / args.patch.name
                    with patch.open("xb") as target:
                        manifest = delta(source, target, runs)
                    patch.rename(args.patch)
                print(json.dumps(manifest), flush=True)
    except (ValueError, OSError, KeyError, struct.error) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
