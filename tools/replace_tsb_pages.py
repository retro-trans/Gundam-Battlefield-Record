"""Replace compressed TSB page payloads while preserving their original layout."""

import argparse
from pathlib import Path
import struct

from texture_tsb import DXT_FORMATS, LINEAR_FLAG, textures


DDS_HEADER_SIZE = 128


def mip_size(width, height, block_size):
    return ((width + 3) // 4) * ((height + 3) // 4) * block_size


def compressed_payload(dds, page):
    kind = page.format & ~LINEAR_FLAG
    if kind not in DXT_FORMATS or page.depth != 1:
        raise ValueError(f"Page {page.index} uses an unsupported format or depth")
    fourcc, block_size = DXT_FORMATS[kind]
    if len(dds) < DDS_HEADER_SIZE or dds[:4] != b"DDS ":
        raise ValueError("Expected a legacy DDS file")
    size, _, height, width, _, depth, levels = struct.unpack_from("<7I", dds, 4)
    pf_size, pf_flags, compression = struct.unpack_from("<II4s", dds, 76)
    caps2, = struct.unpack_from("<I", dds, 112)
    if (size, pf_size, pf_flags, compression) != (124, 32, 4, fourcc) or caps2 or depth > 1:
        raise ValueError(f"Expected a single 2D legacy {fourcc.decode()} DDS texture")
    if (width, height, levels or 1) != (page.width, page.height, page.mipmaps or 1):
        raise ValueError(f"Page {page.index} needs matching dimensions and mip count")
    row_bytes = ((width + 3) // 4) * block_size
    if page.pitch not in (0, row_bytes):
        raise ValueError(f"Page {page.index} uses row padding")

    expected = sum(mip_size(max(width >> n, 1), max(height >> n, 1), block_size)
                   for n in range(levels or 1))
    payload = dds[DDS_HEADER_SIZE:]
    if len(payload) != expected or len(payload) != page.size:
        raise ValueError(f"Page {page.index} needs exactly {page.size} bytes of compressed data")
    return payload


def replace_pages(binary, replacements):
    pages = textures(binary)
    result = bytearray(binary)
    edited = set()
    for index, dds in replacements:
        if index in edited or not 0 <= index < len(pages):
            raise ValueError(f"Duplicate or invalid page index {index}")
        page = pages[index]
        replacement = compressed_payload(dds, page)
        result[page.offset:page.offset + page.size] = replacement
        edited.add(index)
        print(f"Page {index}: {page.width} × {page.height}, {page.mipmaps} mip levels, {page.size} bytes")
    if textures(result) != pages:
        raise ValueError("Replacement altered the texture descriptors")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--page", nargs=2, action="append", required=True, metavar=("INDEX", "DDS"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        original = args.source.read_bytes()
        replacements = [(int(index), Path(file).read_bytes()) for index, file in args.page]
        built = replace_pages(original, replacements)
        if args.write:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("xb") as file:
                file.write(built)
    except (OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
