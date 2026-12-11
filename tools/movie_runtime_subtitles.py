"""Composite English subtitles onto the original decoded movie frames."""

import argparse
import json
from pathlib import Path
import struct

from keystone import KS_ARCH_PPC, KS_MODE_BIG_ENDIAN, KS_MODE_PPC64, Ks
from lz4 import block
from PIL import Image, ImageDraw, ImageFont

from vwf import branch


TRAILER_NAME = b"s_evc_98_008.pam\0"
WIDTH, HEIGHT = 1280, 720
LUMA_SIZE = WIDTH * HEIGHT
CHROMA_SIZE = LUMA_SIZE // 4
VIDEO_START_PTS = 90000
ELF_BASE = 0x10000
FIRST_DATA_VADDR = 0xF70000
FRAME_HOOK = 0x882424
CREATE_HOOK = 0xA3908
DELETE_HOOK = 0xA3688
NAME_SLOT = 24
STATE_SIZE = 32
BITMAP_BUFFER_SIZE = 128 * 1024
PT_LOAD = 1
PROGRAM_HEADER = struct.Struct(">II6Q")
OPACITY = tuple((value * 256 + 127) // 255 for value in range(256))


def pack_rows(styles, width, top):
    data = bytearray()
    for row, pixels in enumerate(styles):
        spans = []
        start = 0
        while start < width:
            style = pixels[start]
            if style is None:
                start += 1
                continue
            end = start + 1
            while end < width and pixels[end] == style and end - start < 32:
                end += 1
            spans.append((start << 21) | ((end - start - 1) << 16) | style)
            start = end
        if spans:
            data.extend(struct.pack(">HH", top + row, len(spans)))
            data.extend(struct.pack(f">{len(spans)}I", *spans))
    data.extend(b"\xff\xff\x00\x00")
    return data


def luma_style(shape, fill):
    if shape == 0:
        return None
    alpha = OPACITY[shape]
    white = OPACITY[min(fill, shape)]
    contribution = (16 * alpha + 219 * white + 128) // 256
    return ((256 - alpha) << 8) | contribution


def chroma_style(shape):
    if shape == 0:
        return None
    alpha = OPACITY[shape]
    return ((256 - alpha) << 8) | ((alpha + 1) // 2)


def caption_masks(events, fonts):
    coverage = Image.new("L", (WIDTH, HEIGHT))
    fill = Image.new("L", coverage.size)
    outer = ImageDraw.Draw(coverage)
    inner = ImageDraw.Draw(fill)
    for style, row in events:
        font = fonts[style]
        if "runtime_font_size" in row:
            font = font.font_variant(size=row["runtime_font_size"])
        lines = row["en"].strip().splitlines()
        if not lines or len(lines) > 3:
            raise ValueError("Expected one to three caption lines")
        x, y = row.get("position", (WIDTH // 2, 670))
        anchor = "ms" if "position" not in row else "mb"
        for index, line in enumerate(lines):
            baseline = y - (font.size + 4) * (len(lines) - 1 - index)
            origin = (x, baseline)
            left, top, right, bottom = outer.textbbox(origin, line, font=font,
                                                     stroke_width=3, anchor=anchor)
            if not (0 < x < WIDTH and 0 < y < HEIGHT):
                raise ValueError(f"Invalid caption position {(x, y)}")
            if right - left >= WIDTH or bottom - top >= HEIGHT:
                raise ValueError(f"Caption exceeds the frame: {line}")
            # Keep the outer stroke on-screen at the extreme edges of source cards.
            origin = (x + max(0, -left) - max(0, right - WIDTH),
                      baseline + max(0, -top) - max(0, bottom - HEIGHT))
            outer.text(origin, line, 255, font=font, stroke_width=3, anchor=anchor)
            inner.text(origin, line, 255, font=font, anchor=anchor)
    return coverage, fill


def caption_spans(events, fonts):
    # Keep native-resolution luma coverage and average the separate 4:2:0 chroma mask.
    # Each style stores the video's weight and a premultiplied caption contribution.
    coverage, fill = caption_masks(events, fonts)
    # Crop only to whole chroma rows while retaining absolute horizontal coordinates.
    bounds = coverage.getbbox()
    if bounds is None:
        raise ValueError("Caption has no visible pixels")
    top = bounds[1] & ~1
    bottom = align(bounds[3], 2)
    crop = (0, top, WIDTH, bottom)
    coverage = coverage.crop(crop)
    shape, bright = coverage.tobytes(), fill.crop(crop).tobytes()
    luma = ([luma_style(outside, inside) for outside, inside in
             zip(shape[offset:offset + WIDTH], bright[offset:offset + WIDTH])]
            for offset in range(0, len(shape), WIDTH))
    half_width = WIDTH // 2
    half_shape = coverage.resize((half_width, (bottom - top) // 2), Image.Resampling.BOX).tobytes()
    chroma = ([chroma_style(value) for value in half_shape[offset:offset + half_width]]
              for offset in range(0, len(half_shape), half_width))
    return pack_rows(luma, WIDTH, top) + pack_rows(chroma, half_width, top // 2)


def caption_intervals(movie):
    speech = "portrait" if movie.get("portrait_dialogue") else "speech"
    events = [(speech, row) for row in movie["segments"]]
    events.extend(("card", row) for row in movie.get("cards", ()))
    edges = sorted({row[field] for _, row in events for field in ("start_ms", "end_ms")})
    for start, end in zip(edges, edges[1:]):
        active = [(style, row) for style, row in events if row["start_ms"] <= start < row["end_ms"]]
        if active:
            yield start, end, active


def caption_table(movies, fonts, address):
    directory_size = NAME_SLOT * (len(movies) + 1)
    data = bytearray(directory_size)
    blocks = {}
    maximum = 0
    for index, (filename, movie) in enumerate(sorted(movies.items())):
        name = filename.encode("ascii")
        if not 0 < len(name) < NAME_SLOT - 4:
            raise ValueError(f"Unsupported movie filename {filename}")
        slots = list(caption_intervals(movie))
        toc = len(data)
        struct.pack_into(">20sI", data, index * NAME_SLOT, name, address + toc)
        data.extend(bytes(12 * (len(slots) + 1)))
        for entry, (start, end, events) in enumerate(slots):
            key = tuple((style, row["en"], tuple(row.get("position", ())), row.get("runtime_font_size"))
                        for style, row in events)
            if key not in blocks:
                bitmap = caption_spans(events, fonts)
                maximum = max(maximum, len(bitmap))
                stream = block.compress(bitmap, mode="high_compression", store_size=False)
                if block.decompress(stream, uncompressed_size=len(bitmap)) != bitmap:
                    raise ValueError("Caption bitmap failed compression readback")
                blocks[key] = address + len(data)
                data.extend(struct.pack(">I", len(stream)))
                data.extend(stream)
                data.extend(bytes(-len(data) % 4))
            struct.pack_into(">III", data, toc + 12 * entry, VIDEO_START_PTS + start * 90,
                             VIDEO_START_PTS + end * 90, blocks[key])
        struct.pack_into(">I", data, toc + 12 * len(slots), 0xFFFFFFFF)
    return data, maximum


def pointer(reg, address):
    return f"lis {reg},{address >> 16}\nori {reg},{reg},{address & 0xffff}"


def draw_frame(flag, scratch):
    # Keep the native decoder state and the ABI's nonvolatile registers intact.
    # The previous 0x220-byte movie stack frame contains a copy of this
    # picture's PTS at +0x80 from cellVdecGetPicItem.
    return f"""
        stdu 1,-0xc0(1)
        std 0,0x70(1)
        std 3,0x78(1)
        std 4,0x80(1)
        std 5,0x88(1)
        std 6,0x90(1)
        std 7,0x98(1)
        std 8,0xa0(1)
        std 10,0xa8(1)
        std 11,0xb0(1)
        std 12,0xb8(1)
        mfcr 0
        std 0,0x68(1)
        mfxer 0
        std 0,0x60(1)
        {pointer(11, flag)}
        lwz 0,0(11)
        cmpwi 7,0,1
        bne 7,finish
        lwz 11,0x130(1)
        lwz 0,0(11)
        cmpwi 7,0,0
        bne 7,finish
        lwz 11,0x48(11)
        lhz 0,0(11)
        cmpwi 7,0,{WIDTH}
        bne 7,finish
        lhz 0,2(11)
        cmpwi 7,0,{HEIGHT}
        bne 7,finish
        lwz 0,0x140(1)
        cmpwi 7,0,0
        bne 7,finish
        lwz 6,0x144(1)
        cmpwi 7,6,-1
        beq 7,finish
        {pointer(11, flag)}
        stw 6,4(11)
        lwz 3,16(11)
    find_cue:
        lwz 0,0(3)
        cmplw 7,6,0
        blt 7,finish
        lwz 0,4(3)
        cmplw 7,6,0
        blt 7,found_cue
        addi 3,3,12
        b find_cue
    found_cue:
        lwz 8,8(3)
        {pointer(11, flag)}
        lwz 9,20(11)
        cmpw 7,8,9
        beq 7,use_bitmap
        stw 8,20(11)

        # Decode one raw LZ4 block into the shared bitmap buffer when the cue changes.
        lwz 6,0(8)
        addi 8,8,4
        add 6,6,8
        {pointer(9, scratch)}
    next_token:
        lbz 12,0(8)
        addi 8,8,1
        srwi 5,12,4
        cmpwi 7,5,15
        bne 7,literal_ready
    literal_length:
        lbz 0,0(8)
        addi 8,8,1
        add 5,5,0
        cmpwi 7,0,255
        beq 7,literal_length
    literal_ready:
        cmpwi 7,5,0
        beq 7,literal_end
    literal_copy:
        lbz 0,0(8)
        stb 0,0(9)
        addi 8,8,1
        addi 9,9,1
        addic. 5,5,-1
        bne literal_copy
    literal_end:
        cmplw 7,8,6
        beq 7,use_bitmap
        lbz 0,0(8)
        lbz 4,1(8)
        slwi 4,4,8
        or 4,4,0
        subf 4,4,9
        addi 8,8,2
        andi. 5,12,15
        cmpwi 7,5,15
        bne 7,match_ready
    match_length:
        lbz 0,0(8)
        addi 8,8,1
        add 5,5,0
        cmpwi 7,0,255
        beq 7,match_length
    match_ready:
        addi 5,5,4
    match_copy:
        lbz 0,0(4)
        stb 0,0(9)
        addi 4,4,1
        addi 9,9,1
        addic. 5,5,-1
        bne match_copy
        b next_token

    use_bitmap:
        {pointer(8, scratch)}
        mr 4,24
        li 6,{WIDTH}
        li 7,0
    draw_row:
        lhz 11,0(8)
        cmplwi 7,11,0xffff
        beq 7,plane_done
        lhz 5,2(8)
        addi 8,8,4
        mullw 3,11,6
        add 3,4,3
    draw_span:
        lwz 12,0(8)
        addi 8,8,4
        srwi 11,12,21
        add 9,3,11
        srwi 0,12,16
        andi. 0,0,31
        addic 0,0,1
        srwi 11,12,8
        andi. 11,11,255
        andi. 12,12,255
        cmpwi 7,7,0
        bne 7,chroma_pixels
    luma_pixels:
        lbz 10,0(9)
        mullw 10,10,11
        addi 10,10,128
        srwi 10,10,8
        add 10,10,12
        stb 10,0(9)
        addi 9,9,1
        addic. 0,0,-1
        bne luma_pixels
        b span_done
    chroma_pixels:
        lbz 10,0(9)
        mullw 10,10,11
        addi 10,10,128
        srwi 10,10,8
        add 10,10,12
        stb 10,0(9)
        lbzx 10,9,7
        mullw 10,10,11
        addi 10,10,128
        srwi 10,10,8
        add 10,10,12
        stbx 10,9,7
        addi 9,9,1
        addic. 0,0,-1
        bne chroma_pixels
    span_done:
        addic. 5,5,-1
        bne draw_span
        b draw_row
    plane_done:
        cmpwi 7,7,0
        bne 7,complete
        addi 8,8,4
        {pointer(4, LUMA_SIZE)}
        add 4,24,4
        li 6,{WIDTH // 2}
        {pointer(7, CHROMA_SIZE)}
        b draw_row
    complete:
        sync
        {pointer(11, flag)}
        lwz 6,0x144(1)
        stw 6,8(11)
    finish:
        ld 0,0x60(1)
        mtxer 0
        ld 0,0x68(1)
        mtcrf 0xff,0
        ld 0,0x70(1)
        ld 3,0x78(1)
        ld 4,0x80(1)
        ld 5,0x88(1)
        ld 6,0x90(1)
        ld 7,0x98(1)
        ld 8,0xa0(1)
        ld 10,0xa8(1)
        ld 11,0xb0(1)
        ld 12,0xb8(1)
        addi 1,1,0xc0
        lwz 9,0x20(30)
    """


def set_movie(flag, directory):
    return f"""
        stdu 1,-0xa0(1)
        std 0,0x70(1)
        std 3,0x78(1)
        std 9,0x80(1)
        std 10,0x88(1)
        std 11,0x90(1)
        std 12,0x98(1)
        {pointer(9, flag)}
        li 0,0
        stw 0,0(9)
        stw 0,4(9)
        stw 0,8(9)
        clrldi 10,25,32
        cmpdi 7,10,0
        beq 7,other_movie
        mr 11,10
    path:
        lbz 12,0(11)
        addi 11,11,1
        cmpwi 7,12,0
        beq 7,basename
        cmpwi 7,12,47
        bne 7,path
        mr 10,11
        b path
    basename:
        {pointer(9, directory)}
    next_name:
        lbz 0,0(9)
        cmpwi 7,0,0
        beq 7,other_movie
        mr 11,9
        mr 12,10
    find_name:
        lbz 0,0(11)
        lbz 3,0(12)
        cmpw 7,0,3
        bne 7,skip_name
        cmpwi 7,0,0
        beq 7,selected
        addi 11,11,1
        addi 12,12,1
        b find_name
    skip_name:
        addi 9,9,{NAME_SLOT}
        b next_name
    selected:
        lwz 11,{NAME_SLOT - 4}(9)
        {pointer(9, flag)}
        stw 11,16(9)
        lwz 12,12(9)
        addi 12,12,1
        stw 12,12(9)
        sync
        li 11,1
        stw 11,0(9)
    other_movie:
        ld 0,0x70(1)
        ld 3,0x78(1)
        ld 9,0x80(1)
        ld 10,0x88(1)
        ld 11,0x90(1)
        ld 12,0x98(1)
        addi 1,1,0xa0
        cmpwi 7,30,0
    """


def assemble(assembler, code, location, return_to):
    compiled = bytes(assembler.asm(code, addr=location)[0])
    return compiled + struct.pack(">I", branch(location + len(compiled), return_to))


def align(value, boundary):
    return (value + boundary - 1) & ~(boundary - 1)


def overlay_executable(executable, movies, font):
    image = bytearray(executable)
    headers = struct.unpack_from(">Q", image, 32)[0]
    entry_size = struct.unpack_from(">H", image, 54)[0]
    _, _, _, _, _, code_size, code_mem, _ = PROGRAM_HEADER.unpack_from(image, headers)
    if code_size != code_mem:
        raise ValueError("Unexpected text segment layout")
    second = headers + entry_size
    kind, flags, data_offset, data_addr, _, _, data_mem, data_alignment = PROGRAM_HEADER.unpack_from(image, second)
    if kind != PT_LOAD or flags & 2 == 0 or data_addr != FIRST_DATA_VADDR:
        raise ValueError("Expected the game's writable data segment")
    flag = align(data_addr + data_mem, 16)
    scratch = flag + STATE_SIZE
    data_end = scratch + BITMAP_BUFFER_SIZE
    struct.pack_into(">Q", image, second + 40, data_end - data_addr)

    start = align(ELF_BASE + code_size, 16)
    table = align(data_end, data_alignment)
    fonts = caption_fonts(font)
    table_bytes, maximum = caption_table(movies, fonts, table)
    if maximum > BITMAP_BUFFER_SIZE:
        raise ValueError(f"Caption bitmap exceeds the scratch buffer ({maximum:,} bytes)")
    read_only = second + entry_size
    empty = PROGRAM_HEADER.unpack_from(image, read_only)
    if empty[:2] != (PT_LOAD, 4) or any(empty[3:7]) or empty[7] != data_alignment:
        raise ValueError("Expected the disc executable's unused read-only segment")
    table_offset = align(len(image), data_alignment)
    image.extend(bytes(table_offset - len(image)))
    image.extend(table_bytes)
    PROGRAM_HEADER.pack_into(image, read_only, PT_LOAD, 4, table_offset, table, table,
                             len(table_bytes), len(table_bytes), data_alignment)
    assembler = Ks(KS_ARCH_PPC, KS_MODE_PPC64 | KS_MODE_BIG_ENDIAN)
    frame_code = assemble(assembler, draw_frame(flag, scratch), start, FRAME_HOOK + 4)
    create = align(start + len(frame_code), 16)
    create_code = assemble(assembler, set_movie(flag, table), create, CREATE_HOOK + 4)
    delete = align(create + len(create_code), 16)
    end_movie = f"{pointer(12, flag)}\nli 0,0\nstw 0,0(12)\nstdu 1,-0xa0(1)"
    parts = [
        (start, frame_code),
        (create, create_code),
        (delete, assemble(assembler, end_movie, delete, DELETE_HOOK + 4)),
    ]
    last = ELF_BASE + code_size
    for address, data in parts:
        end = address + len(data)
        if address < last or end > ELF_BASE + data_offset or any(image[address - ELF_BASE:end - ELF_BASE]):
            raise ValueError(f"Movie overlay does not fit in ELF padding ({address:#x} to {end:#x})")
        image[address - ELF_BASE:end - ELF_BASE] = data
        last = end
    struct.pack_into(">QQ", image, headers + 32, last - ELF_BASE, last - ELF_BASE)
    for site, expected, target in ((FRAME_HOOK, 0x813E0020, start),
                                   (CREATE_HOOK, 0x2F9E0000, create),
                                   (DELETE_HOOK, 0xF821FF61, delete)):
        offset = site - ELF_BASE
        if struct.unpack_from(">I", image, offset)[0] != expected:
            raise ValueError(f"Unexpected movie instruction at {site:#x}")
        struct.pack_into(">I", image, offset, branch(site, target))
    return image, last - start + len(table_bytes)


def caption_fonts(font):
    return {"speech": font, "portrait": font.font_variant(size=34), "card": font.font_variant(size=37)}


def load_cues(path):
    sources = sorted(path.glob("*.en.json")) if path.is_dir() else [path]
    movies = {}
    for source in sources:
        movie = json.loads(source.read_text(encoding="utf-8-sig"))
        key = Path(movie["movie"]).name
        if movie["schema"] != 1 or key in movies:
            raise ValueError(f"Unsupported cue file or duplicate movie in {source}")
        movies[key] = movie
    if not movies:
        raise ValueError("No movie cue files found")
    return movies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path, help="Decrypted BLJS-10050 01.00 executable")
    parser.add_argument("cues", type=Path, help="English subtitle JSON or its containing directory")
    parser.add_argument("output", type=Path, help="Path for the patched raw ELF")
    parser.add_argument("--font", type=Path, default=Path("C:/Windows/Fonts/arial.ttf"))
    args = parser.parse_args()
    if args.elf.resolve() == args.output.resolve():
        parser.error("Choose a separate output path")
    executable = args.elf.read_bytes()
    if not executable.startswith(b"\x7fELF"):
        parser.error("The input must be a decrypted ELF")
    movies = load_cues(args.cues)
    font = ImageFont.truetype(str(args.font), 40)
    patched, size = overlay_executable(executable, movies, font)
    with args.output.open("xb") as output:
        output.write(patched)
    print(f"Built runtime subtitles for {len(movies)} movies ({size:,} bytes of subtitle data and code)")


if __name__ == "__main__":
    main()
