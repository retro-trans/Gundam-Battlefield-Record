"""Inventory BlueFox TSB textures and decode UI pages for localization review."""

import argparse
from dataclasses import asdict, dataclass
from fnmatch import fnmatchcase
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import struct

from arb import Archive


DXT_FORMATS = {0x86: (b"DXT1", 8), 0x87: (b"DXT3", 16), 0x88: (b"DXT5", 16)}
LINEAR_FLAG = 0x20
UI_PREFIXES = ("game/interface/", "game/access_disp/")


@dataclass(frozen=True)
class Texture:
    index: int
    offset: int
    size: int
    format: int
    mipmaps: int
    width: int
    height: int
    depth: int
    pitch: int

    @classmethod
    def parse(cls, binary, index, address, end):
        if address + 44 > end:
            raise ValueError(f"Short texture descriptor at page {index}")
        relative, size, kind, levels = struct.unpack_from(">IIBB", binary, address + 16)
        width, height, depth = struct.unpack_from(">HHH", binary, address + 32)
        pitch = struct.unpack_from(">I", binary, address + 40)[0]
        offset = address + relative
        if not (address + 44 <= offset <= offset + size <= end and width and height and depth):
            raise ValueError(f"Invalid dimensions or payload at page {index}")
        return cls(index, offset, size, kind, levels, width, height, depth, pitch)

    def decode(self, binary):
        from PIL import Image

        kind = self.format & ~LINEAR_FLAG
        if self.depth != 1:
            raise ValueError(f"Unsupported texture depth {self.depth}")
        if kind in DXT_FORMATS:
            codec, block_size = DXT_FORMATS[kind]
            width = (self.width + 3) // 4
            height = (self.height + 3) // 4
            row_bytes = width * block_size
            pitch = self.pitch or row_bytes
            if pitch < row_bytes or self.size < pitch * height:
                raise ValueError("Texture is missing DXT blocks")
            data = b"".join(binary[self.offset + y * pitch:self.offset + y * pitch + row_bytes] for y in range(height))
            header = struct.pack("<7I11I", 124, 0x81007, self.height, self.width, len(data), 0, 1, *([0] * 11))
            header += struct.pack("<II4s5I", 32, 4, codec, 0, 0, 0, 0, 0)
            header += struct.pack("<5I", 0x1000, 0, 0, 0, 0)
            with Image.open(BytesIO(b"DDS " + header + data)) as page:
                return page.convert("RGBA")
        if self.format == 0xA5 and self.pitch >= self.width * 4 and self.size >= self.pitch * self.height:
            data = binary[self.offset:self.offset + self.pitch * self.height]
            return Image.frombytes("RGBA", (self.width, self.height), data, "raw", "ARGB", self.pitch)
        raise ValueError(f"Unsupported texture format {self.format:#04x}")


def textures(binary):
    if len(binary) < 16:
        raise ValueError("Short TSB header")
    magic, table_end, count, total = struct.unpack_from(">4sIII", binary)
    if magic != b"TEX " or total != len(binary) or not 16 + count * 4 <= table_end <= total:
        raise ValueError("Invalid TSB header")
    offsets = struct.unpack_from(f">{count}I", binary, 16)
    if offsets and (offsets[0] != table_end or any(a >= b for a, b in zip(offsets, offsets[1:]))):
        raise ValueError("Invalid TSB offsets")
    return [Texture.parse(binary, i, start, end)
            for i, (start, end) in enumerate(zip(offsets, (*offsets[1:], total)))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--include", action="append", default=[], help="archive path glob, repeat to select more assets")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    catalog = {}
    with args.archive.open("rb") as stream:
        archive = Archive(stream)
        chosen = [entry for entry in archive.entries if entry.path.endswith(".tsb") and (
            any(fnmatchcase(entry.path, mask) for mask in args.include) if args.include else
            entry.path.count("/") == 2 and entry.path.startswith(UI_PREFIXES))]
        if not chosen:
            parser.error("No matching TSB assets")
        if args.write:
            args.destination.mkdir(parents=True, exist_ok=False)
        for entry in chosen:
            binary = archive.read(entry)
            try:
                pages = textures(binary)
            except (ValueError, struct.error) as error:
                catalog[entry.path] = {"error": str(error)}
                print(f"{entry.path}: {error}")
                continue
            rows = []
            for page in pages:
                row = asdict(page)
                if args.write:
                    relative = PurePosixPath(entry.path).with_suffix("") / f"{page.index:04d}.png"
                    try:
                        decoded = page.decode(binary)
                    except (OSError, ValueError) as error:
                        row["error"] = str(error)
                    else:
                        path = args.destination / Path(relative)
                        path.parent.mkdir(parents=True, exist_ok=True)
                        decoded.save(path)
                        row["png"] = relative.as_posix()
                rows.append(row)
            catalog[entry.path] = {"pages": rows}
            print(f"{entry.path}: {len(pages)} pages")
    if args.write:
        (args.destination / "textures.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
