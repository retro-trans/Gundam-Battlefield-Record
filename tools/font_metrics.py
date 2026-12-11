"""Inspect the game's proportional glyph bounds and preview English text."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import struct

from texture_tsb import textures


@dataclass(frozen=True)
class Glyph:
    bounds: tuple
    page: int
    column: int
    row: int

    @property
    def width(self):
        left, _, right, _ = self.bounds
        return right - left


class Font:
    def __init__(self, binary):
        header, count, self.cell_width, self.cell_height = struct.unpack_from("<IHBB", binary)
        table_end, pages = struct.unpack_from("<II", binary, 16)
        if header != 32 or table_end != header + count * 16 or table_end + 4 * pages != len(binary):
            raise ValueError("Unexpected font glyph table size")
        self.glyphs = {}
        self.pages = pages
        self.page_dimensions = tuple(struct.iter_unpack("<HH", binary[table_end:]))
        for address in range(header, table_end, 16):
            code, left, right, top, bottom, page, column, row = struct.unpack_from("<HBBBB2xBBB", binary, address)
            if left > right or page >= pages:
                raise ValueError(f"Invalid glyph bounds or page for U+{code:04X}")
            self.glyphs.setdefault(chr(code), Glyph((left, top, right + 1, bottom + 1), page, column, row))

    def bounds_width(self, line, gap=1):
        if not line:
            return 0
        return sum(self.glyphs[char].width for char in line) + gap * (len(line) - 1)

    def preview(self, texture, text, destination):
        from PIL import Image

        pages = textures(texture)
        if len(pages) != self.pages or any(page.format != 0x88 for page in pages):
            raise ValueError("Texture pages do not match the font")
        scale = pages[0].width // self.page_dimensions[0][0]
        if scale < 1 or any((page.width, page.height) != (width * scale, height * scale)
                            for page, (width, height) in zip(pages, self.page_dimensions)):
            raise ValueError("Texture pages do not share an integral scale")
        atlas = {}
        lines = text.split("\n")
        width = max(self.bounds_width(line) for line in lines)
        out = Image.new("RGBA", (max(1, width * scale), len(lines) * self.cell_height * scale), (21, 27, 34, 255))
        for row, line in enumerate(lines):
            x = 0
            for char in line:
                glyph = self.glyphs[char]
                if char != " ":
                    if glyph.page not in atlas:
                        atlas[glyph.page] = pages[glyph.page].decode(texture)
                    left, top, right, bottom = glyph.bounds
                    if top >= bottom:
                        top, bottom = 0, self.cell_height
                    base_x = glyph.column * (self.cell_width + 1)
                    base_y = glyph.row * (self.cell_height + 1)
                    crop = atlas[glyph.page].crop(((base_x + left) * scale, (base_y + top) * scale,
                                                  (base_x + right) * scale, (base_y + bottom) * scale))
                    out.alpha_composite(crop, (x * scale, (row * self.cell_height + top) * scale))
                x += glyph.width + 1
        with destination.open("xb") as output:
            out.save(output, format="PNG")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font", type=Path)
    parser.add_argument("text")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        font = Font(args.font.read_bytes())
        for line in args.text.split("\n"):
            print(f"{font.bounds_width(line)} px using glyph bounds and a 1 px gap: {ascii(line)}")
        if args.preview and args.write:
            args.preview.parent.mkdir(parents=True, exist_ok=True)
            font.preview(args.font.with_suffix(".tsb").read_bytes(), args.text, args.preview)
    except (KeyError, OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
