"""Use the game's proportional measure and draw paths for printable ASCII."""

import argparse
from hashlib import sha256
from pathlib import Path
import struct


ELF_SHA256 = "050007cd6e1842c6e293f93486c78271ae9db510830cf3ad89d8c7df75afda4a"
ELF_TEXT_BASE = 0x10000
PROGRAM_HEADER = struct.Struct(">II6Q")
TRAMPOLINE_WORDS = 7
SPACING_WORDS = 11
ASCII_ADVANCE_PADDING = 8
SD_ASCII_ADVANCE_PADDING = 3
VIDEO_MODE_ADDRESS = 0x019ABD1C
VIDEO_MODE_480 = 4

# BF_FText's flag is zero in its per-glyph mode. Each original branch
# is taken with CR7 set by a comparison of the flag against zero.
# Site, original opcode, character register, variable path, fixed path.
PATCHES = (
    (0x875F6C, 0x419E012C, 4, 0x876098, 0x875F70, "measure width"),
    (0x87668C, 0x419E0284, 29, 0x876910, 0x876690, "adjust left bearing"),
    (0x87681C, 0x409EFDBC, 29, 0x876820, 0x8765D8, "advance pen"),
)
SPACING_SITES = ((0x8760BC, "measure ASCII advance padding"), (0x87684C, "draw ASCII advance padding"))
EXTSW_R3 = 0x7C6307B4


def branch(address, target):
    distance = target - address
    if distance % 4 or not -0x02000000 <= distance < 0x02000000:
        raise ValueError(f"Branch from {address:#x} to {target:#x} is out of range")
    return 0x48000000 | (distance & 0x03FFFFFC)


def trampoline(address, char, variable, fixed):
    return (
        0x419E0014,                     # beq cr7, variable branch (flag already zero)
        0x2B800020 | (char << 16),      # cmplwi cr7, char, 0x20
        0x419C0010,                     # blt cr7, fixed branch
        0x2B80007E | (char << 16),      # cmplwi cr7, char, 0x7e
        0x419D0008,                     # bgt cr7, fixed branch
        branch(address + 20, variable),
        branch(address + 24, fixed),
    )


def spacing_trampoline(address, resume):
    # Fixed-width styles already apply tracking tuned to the nominal cell.
    # Add the same padding to both width paths while retaining that tracking.
    return (
        0x899E00DC,                     # lbz r12, 0xdc(r30), original fixed-width flag
        0x2F8C0000,                     # cmpwi cr7, r12, 0
        0x419E001C,                     # beq cr7, original extsw
        0xA19F0046,                     # lhz r12, 0x46(r31), FChar character code
        0x2B8C0020,                     # cmplwi cr7, r12, 0x20
        0x419C0010,                     # blt cr7, original extsw
        0x2B8C007E,                     # cmplwi cr7, r12, 0x7e
        0x419D0008,                     # bgt cr7, original extsw
        0x38630000 | ASCII_ADVANCE_PADDING,
        EXTSW_R3,
        branch(address + 40, resume),
    )


def enable(data):
    if sha256(data).hexdigest() != ELF_SHA256:
        raise ValueError("Expected the decrypted BLJS-10050 01.00 EBOOT.elf")
    phoff = struct.unpack_from(">Q", data, 32)[0]
    phsize = struct.unpack_from(">H", data, 54)[0]
    kind, flags, offset, address, _, filesz, memsz, _ = PROGRAM_HEADER.unpack_from(data, phoff)
    second_offset, second_base = struct.unpack_from(">QQ", data, phoff + phsize + 8)
    if (kind, flags, offset, address) != (1, 0x400005, 0, ELF_TEXT_BASE) or filesz != memsz:
        raise ValueError("Unexpected executable segment layout")
    cave = (filesz + 15) & ~15
    spacing = cave + TRAMPOLINE_WORDS * 4 * len(PATCHES)
    end = spacing + SPACING_WORDS * 4 * len(SPACING_SITES)
    if end > second_offset or ELF_TEXT_BASE + end > second_base or any(data[filesz:end]):
        raise ValueError("ELF segment padding is unavailable for the font code")

    result = bytearray(data)
    struct.pack_into(">QQ", result, phoff + 32, end, end)
    for index, (address, expected, char, variable, fixed, purpose) in enumerate(PATCHES):
        offset = address - ELF_TEXT_BASE
        original = struct.unpack_from(">I", data, offset)[0]
        if original != expected:
            raise ValueError(f"Unexpected opcode at {address:#x} for {purpose}")
        stub = cave + index * TRAMPOLINE_WORDS * 4
        runtime_address = stub + ELF_TEXT_BASE
        struct.pack_into(">I", result, offset, branch(address, runtime_address))
        struct.pack_into(">7I", result, stub, *trampoline(runtime_address, char, variable, fixed))
    for index, (address, purpose) in enumerate(SPACING_SITES):
        offset = address - ELF_TEXT_BASE
        if struct.unpack_from(">I", data, offset)[0] != EXTSW_R3:
            raise ValueError(f"Unexpected opcode at {address:#x} for {purpose}")
        stub = spacing + index * SPACING_WORDS * 4
        runtime_address = stub + ELF_TEXT_BASE
        struct.pack_into(">I", result, offset, branch(address, runtime_address))
        struct.pack_into(">11I", result, stub, *spacing_trampoline(runtime_address, address + 4))
    return bytes(result)


def adjust_sd_spacing(data):
    """Reduce 480p ASCII padding in an ELF that already has the VWF hooks."""
    if data[:6] != b"\x7fELF\x02\x02":
        raise ValueError("Expected an already patched BLJS-10050 ELF")
    phoff = struct.unpack_from(">Q", data, 32)[0]
    phsize = struct.unpack_from(">H", data, 54)[0]
    code = PROGRAM_HEADER.unpack_from(data, phoff)
    writable = PROGRAM_HEADER.unpack_from(data, phoff + phsize)
    if (code[:4] != (1, 0x400005, 0, ELF_TEXT_BASE) or code[5] != code[6]
            or writable[:2] != (1, 0x600006)
            or not writable[3] + writable[5] <= VIDEO_MODE_ADDRESS < writable[3] + writable[6]):
        raise ValueError("Unexpected code segment or video mode storage")
    # The game's cellVideoOutConfigure call reads its resolution byte here.
    # The original initialization is present even in builds with movie hooks.
    if struct.unpack_from(">I", data, 0x838B88 - ELF_TEXT_BASE)[0] != 0x48333C2D:
        raise ValueError("Expected the BLJS-10050 video configuration call")

    cave = (code[5] + 15) & ~15
    end = cave + 7 * 4 * len(SPACING_SITES)
    if end > writable[2] or ELF_TEXT_BASE + end > writable[3] or any(data[code[5]:end]):
        raise ValueError("ELF segment padding is unavailable for the 480p code")
    result = bytearray(data)
    for address, purpose in SPACING_SITES:
        opcode = struct.unpack_from(">I", data, address - ELF_TEXT_BASE)[0]
        if opcode & 0xFC000003 != 0x48000000:
            raise ValueError(f"Expected the VWF branch for {purpose}")
        distance = opcode & 0x03FFFFFC
        if distance & 0x02000000:
            distance -= 0x04000000
        original_stub = address + distance
        stub_offset = original_stub - ELF_TEXT_BASE
        words = spacing_trampoline(original_stub, address + 4)
        if struct.unpack_from(">11I", data, stub_offset) != words:
            raise ValueError(f"Unexpected VWF trampoline for {purpose}")
        padding_instruction = original_stub + 32
        entry = cave + ELF_TEXT_BASE
        high = (VIDEO_MODE_ADDRESS + 0x8000) >> 16
        low = VIDEO_MODE_ADDRESS & 0xFFFF
        instructions = (
            0x3D800000 | high,                       # lis r12, upper address
            0x898C0000 | low,                        # lbz r12, video mode
            0x2B8C0000 | VIDEO_MODE_480,             # cmplwi cr7, r12, 4
            0x38630000 | SD_ASCII_ADVANCE_PADDING,   # addi r3, r3, 3
            0x419E0008,                             # beq cr7, resume branch
            0x38630000 | (ASCII_ADVANCE_PADDING - SD_ASCII_ADVANCE_PADDING),
            branch(entry + 24, padding_instruction + 4),
        )
        struct.pack_into(">I", result, padding_instruction - ELF_TEXT_BASE,
                         branch(padding_instruction, entry))
        struct.pack_into(">7I", result, cave, *instructions)
        cave += len(instructions) * 4
    struct.pack_into(">QQ", result, phoff + 32, end, end)
    return bytes(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--adjust-sd-spacing", action="store_true",
                        help="apply the 480p spacing adjustment to an existing VWF ELF")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        original = args.elf.read_bytes()
        if args.adjust_sd_spacing:
            data = adjust_sd_spacing(original)
            print(f"ASCII advance padding at 480p is {SD_ASCII_ADVANCE_PADDING} atlas units")
        else:
            data = enable(original)
            sites = [(address, opcode, purpose) for address, opcode, _, _, _, purpose in PATCHES]
            sites.extend((address, EXTSW_R3, purpose) for address, purpose in SPACING_SITES)
            for address, opcode, purpose in sites:
                patch = struct.unpack_from(">I", data, address - ELF_TEXT_BASE)[0]
                print(f"{address:#010x} {opcode:08x} -> {patch:08x}  {purpose}")
        if args.output and args.write:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("xb") as output:
                output.write(data)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
