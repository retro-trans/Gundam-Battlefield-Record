"""Repack the disc's sector-aligned movie archives with reviewed PAMF files."""

from collections import defaultdict
from pathlib import Path
import struct

from arb import Archive, SECTOR


MOVIE_ARCHIVES = frozenset({"movie.arb", "movie2.arb"})
CHUNK_SIZE = 8 * 1024 * 1024
PAMF_HEADER = struct.Struct(">8sII")


def movie_path(name):
    return Path("PS3_GAME/USRDIR") / name


def sector_entries(archive):
    ordered = sorted(archive.entries, key=lambda entry: entry.offset)
    offset = 0
    for entry in ordered:
        if entry.offset != offset or entry.size % SECTOR:
            raise ValueError(f"Movie archive entry is out of sector order: {entry.path}")
        offset += entry.size
    if archive.size != archive.data_start + offset:
        raise ValueError("Movie archive has bytes outside its indexed entries")
    return ordered


def checked_movie_size(archive, entry, candidate):
    archive.stream.seek(archive.data_start + entry.offset)
    expected_version = archive.stream.read(8)
    with candidate.open("rb") as stream:
        header = stream.read(PAMF_HEADER.size)
        if len(header) != PAMF_HEADER.size:
            raise ValueError(f"Incomplete PAMF header: {candidate.name}")
        version, header_sectors, stream_sectors = PAMF_HEADER.unpack(header)
        size = stream.seek(0, 2)
    if (not version.startswith(b"PAMF") or version != expected_version or not header_sectors or not stream_sectors
            or size != (header_sectors + stream_sectors) * SECTOR):
        raise ValueError(f"PAMF version or sector sizes differ from the expected format: {candidate.name}")
    return size


def movie_replacements(disc, requests):
    requested = defaultdict(list)
    for name, candidate in requests:
        if name not in MOVIE_ARCHIVES:
            raise ValueError(f"Unsupported movie archive: {name}")
        requested[movie_path(name)].append(Path(candidate))

    replacements = {}
    for path, candidates in requested.items():
        with (disc / path).open("rb") as source:
            archive = Archive(source)
            sector_entries(archive)
            entries = {Path(entry.path).name: entry for entry in archive.entries if entry.path.endswith(".pam")}
            if len(entries) != sum(entry.path.endswith(".pam") for entry in archive.entries):
                raise ValueError(f"Duplicate PAMF filenames in {path.name}")
            edits = {}
            for candidate in candidates:
                entry = entries.get(candidate.name)
                if entry is None or entry.path in edits:
                    raise ValueError(f"Missing or duplicate replacement in {path.name}: {candidate.name}")
                checked_movie_size(archive, entry, candidate)
                edits[entry.path] = candidate
            replacements[path] = edits
    return replacements


def copy_exact(source, output, size):
    while size:
        block = source.read(min(size, CHUNK_SIZE))
        if not block:
            raise ValueError("Movie archive input ended early")
        output.write(block)
        size -= len(block)


def repack_movie_archive(source_path, destination, edits):
    with source_path.open("rb") as source:
        archive = Archive(source)
        layout = []
        offset = 0
        for entry in sector_entries(archive):
            candidate = edits.get(entry.path)
            size = checked_movie_size(archive, entry, candidate) if candidate else entry.size
            if offset + size > 0xFFFFFFFF:
                raise ValueError(f"Movie archive exceeds its 32-bit index range: {entry.path}")
            layout.append((entry, offset, size, candidate))
            offset += size

        with destination.open("xb") as output:
            source.seek(0)
            copy_exact(source, output, archive.data_start)
            for entry, _, size, candidate in layout:
                if candidate:
                    with candidate.open("rb") as stream:
                        copy_exact(stream, output, size)
                else:
                    source.seek(archive.data_start + entry.offset)
                    copy_exact(source, output, size)
            for entry, offset, size, _ in layout:
                output.seek(entry.record)
                output.write(struct.pack(">II", offset, size))

    with destination.open("rb") as output:
        verified = Archive(output)
        written = sector_entries(verified)
        expected = [(entry.path, offset, size) for entry, offset, size, _ in layout]
        if [(entry.path, entry.offset, entry.size) for entry in written] != expected:
            raise ValueError("Rebuilt movie archive index differs from the expected layout")
        for entry, offset, size, candidate in layout:
            if candidate:
                output.seek(verified.data_start + offset)
                with candidate.open("rb") as stream:
                    for position in range(0, size, CHUNK_SIZE):
                        length = min(size - position, CHUNK_SIZE)
                        block = stream.read(length)
                        if len(block) != length or block != output.read(length):
                            raise ValueError(f"Rebuilt movie payload differs: {entry.path}")
