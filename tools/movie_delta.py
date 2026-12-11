"""Write and verify an xdelta-compatible delta for Battlefield Record archives."""

import argparse
import hashlib
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import zlib

from arb import Archive
from movie_archive import CHUNK_SIZE, sector_entries


# RFC 3284, built-in code table with no secondary compression.
VCDIFF_HEADER = b"\xd6\xc3\xc4\x00\x00"
VCD_ADLER32 = 0x04
VCD_SOURCE = 0x01
VCD_ADD = b"\x01"
VCD_COPY_SELF = b"\x13"


def integer(value):
    parts = [value & 0x7F]
    value >>= 7
    while value:
        parts.append(0x80 | (value & 0x7F))
        value >>= 7
    return bytes(reversed(parts))


def window(output, data, source_offset=None):
    length = integer(len(data))
    checksum = struct.pack(">I", zlib.adler32(data))
    if source_offset is None:
        source = bytes([VCD_ADLER32])
        instructions = VCD_ADD + length
        addresses = b""
    else:
        source = bytes([VCD_ADLER32 | VCD_SOURCE]) + length + integer(source_offset)
        data = b""
        instructions = VCD_COPY_SELF + length
        addresses = b"\x00"
    header = length + b"\x00" + integer(len(data)) + integer(len(instructions)) + integer(len(addresses)) + checksum
    delta_length = len(header) + len(data) + len(instructions) + len(addresses)
    output.write(source + integer(delta_length) + header)
    output.write(data)
    output.write(instructions + addresses)


def matching_entries(stock, built):
    source = Archive(stock)
    target = Archive(built)
    sector_entries(source)
    entries = sector_entries(target)
    if source.data_start != target.data_start or list(source.by_path) != list(target.by_path):
        raise ValueError("The archive index differs from the original")
    return source, target, entries


def encode(stock, built, output):
    source, target, entries = matching_entries(stock, built)
    checksum = hashlib.sha256()
    output.write(VCDIFF_HEADER)
    built.seek(0)
    prefix = built.read(target.data_start)
    checksum.update(prefix)
    window(output, prefix)
    for entry in entries:
        original = source.by_path[entry.path]
        match_size = original.size == entry.size
        for offset in range(0, entry.size, CHUNK_SIZE):
            length = min(CHUNK_SIZE, entry.size - offset)
            data = built.read(length)
            if len(data) != length:
                raise ValueError(f"Short read at {entry.path}")
            checksum.update(data)
            from_source = None
            if match_size:
                address = source.data_start + original.offset + offset
                stock.seek(address)
                if stock.read(length) == data:
                    from_source = address
            window(output, data, from_source)
    return checksum.hexdigest()


def encode_fixed_offsets(stock, built, output):
    """Copy unchanged blocks at their original offsets and store edited blocks."""
    checksum = hashlib.sha256()
    output.write(VCDIFF_HEADER)
    offset = 0
    block_size = 1024 * 1024
    for data in iter(lambda: built.read(block_size), b""):
        original = stock.read(len(data))
        checksum.update(data)
        window(output, data, offset if original == data else None)
        offset += len(data)
    return checksum.hexdigest()


def decoded_hash(xdelta, original, delta):
    command = [str(xdelta), "-d", "-c", "-s", str(original), str(delta)]
    checksum = hashlib.sha256()
    with subprocess.Popen(command, stdout=subprocess.PIPE) as decoder:
        for chunk in iter(lambda: decoder.stdout.read(CHUNK_SIZE), b""):
            checksum.update(chunk)
        if decoder.wait():
            raise ValueError("xdelta rejected the generated delta")
    return checksum.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("built", type=Path)
    parser.add_argument("delta", type=Path)
    parser.add_argument("--xdelta", type=Path, required=True)
    parser.add_argument("--fixed-offsets", action="store_true",
                        help="compare blocks by file offset for game.arb")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        if args.delta.exists() or not args.xdelta.is_file():
            raise ValueError("Supply a new delta path and an existing xdelta executable")
        with args.original.open("rb") as stock, args.built.open("rb") as built:
            if args.fixed_offsets:
                print("Compare one-megabyte blocks at matching file offsets", flush=True)
            else:
                _, _, entries = matching_entries(stock, built)
                print(f"Compare {len(entries)} movie archive entries", flush=True)
            if not args.write:
                return
            args.delta.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(prefix="movie-delta-", dir=args.delta.parent) as temporary:
                candidate = Path(temporary) / args.delta.name
                encoder = encode_fixed_offsets if args.fixed_offsets else encode
                with candidate.open("xb") as output:
                    expected = encoder(stock, built, output)
                actual = decoded_hash(args.xdelta.resolve(), args.original.resolve(), candidate.resolve())
                if actual != expected:
                    raise ValueError("Decoded archive hash does not match the build")
                candidate.rename(args.delta)
        print(f"Verified {args.delta.stat().st_size} bytes. SHA-256 {actual}")
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
