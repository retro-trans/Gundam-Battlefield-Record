"""Stage a Battlefield Record disc folder for a PS3 that accepts debug SELF files."""

import argparse
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from ps3_disc import read_sfo
from update_movies import DISC, VERSION
from vwf import PROGRAM_HEADER


EBOOT = Path("PS3_GAME/USRDIR/EBOOT.BIN")
SFO = Path("PS3_GAME/PARAM.SFO")
ELF_HEADER = struct.Struct(">16sHHIQQQIHHHHHH")
SECTION_HEADER = struct.Struct(">IIQQQQIIQQ")
SELF_HEADER = struct.Struct(">4sIHHI12Q")
SECTION_INFO = struct.Struct(">QQ4I")
SCE_VERSION = struct.Struct(">4IHH3I2Q")
CONTROL = struct.Struct(">IIQ")
VERSION_NAME = b".sceversion\0"
STOCK_EBOOT_SHA256 = "0c83a1ce0dfd7cddeb8c57e5d7ff229b4b2c53d2da6368b727948ea74b3c048a"


def elf_tables(data):
    ident, kind, machine, _, _, phoff, shoff, _, size, phsize, phnum, shsize, shnum, names = ELF_HEADER.unpack_from(data)
    if (ident[:7], kind, machine, size, phsize, shsize) != (
        b"\x7fELF\x02\x02\x01", 2, 21, ELF_HEADER.size, PROGRAM_HEADER.size, SECTION_HEADER.size
    ):
        raise ValueError("Expected a big-endian PPU executable")
    if not size <= phoff <= phoff + phnum * phsize <= len(data) or not 0 < names < shnum:
        raise ValueError("Invalid ELF program headers or section name index")
    if not size <= shoff <= shoff + shnum * shsize <= len(data):
        raise ValueError("Invalid ELF section headers")
    programs = [PROGRAM_HEADER.unpack_from(data, phoff + i * phsize) for i in range(phnum)]
    sections = [SECTION_HEADER.unpack_from(data, shoff + i * shsize) for i in range(shnum)]
    if any(offset + filesize > len(data) for _, _, offset, _, _, filesize, _, _ in programs):
        raise ValueError("ELF program segment extends beyond the file")
    return phoff, shoff, programs, sections, names


def restore_version(elf, stock):
    """Restore the original SDK version table outside the executable's segments."""
    _, _, programs, sections, names = elf_tables(elf)
    stock_header = SELF_HEADER.unpack_from(stock)
    stock_version = SCE_VERSION.unpack_from(stock, stock_header[13])
    index = stock_version[4]
    version_start, version_size = stock_version[-2:]
    name_index, kind, _, _, offset, size, *_ = sections[index]
    strings = sections[names]
    name_offset = strings[4] + name_index
    if (kind, offset, size) != (1, version_start - stock_header[5], version_size):
        raise ValueError("The ELF SDK version section does not match the disc executable")
    if strings[1] != 3 or name_index + len(VERSION_NAME) > strings[5]:
        raise ValueError("The ELF section name table has no SDK version entry")

    version_text = stock[version_start:version_start + version_size]
    # PSL1GHT reads this section as a C string. Its terminator in this ELF is
    # the leading NUL of the adjacent section-name table.
    if len(version_text) != size or b"\0" in version_text or elf[offset + size:offset + size + 1] != b"\0":
        raise ValueError("Unexpected SDK version list or terminator")
    payload = bytearray(elf)
    for start, data in ((offset, version_text), (name_offset, VERSION_NAME)):
        end = start + len(data)
        if end > len(elf) or any(
            filesize and segment < end and start < segment + filesize
            for _, _, segment, _, _, filesize, _, _ in programs
        ):
            raise ValueError("SDK metadata would overwrite a program segment")
        if any(elf[start:end]) and elf[start:end] != data:
            raise ValueError("SDK metadata overlaps existing non-stock bytes")
        payload[start:end] = data
    return bytes(payload)


def finalize_container(data, elf, stock):
    """Validate the fSELF and retain the stock supplemental metadata."""
    header = SELF_HEADER.unpack_from(data)
    stock_header = SELF_HEADER.unpack_from(stock)
    base, size = header[5:7]
    if header[:4] != (b"SCE\0", 2, 0x8000, 1) or size != len(elf) or data[base:] != elf:
        raise ValueError("Debug SELF ELF payload failed exact readback")
    phoff, shoff, programs, _, _ = elf_tables(elf)
    phdr_size = len(programs) * PROGRAM_HEADER.size
    if (data[header[9]:header[9] + ELF_HEADER.size] != elf[:ELF_HEADER.size]
        or data[header[10]:header[10] + phdr_size] != elf[phoff:phoff + phdr_size]
        or header[11] != base + shoff):
        raise ValueError("Debug SELF ELF or program header copies differ")
    for i, (kind, _, offset, _, _, filesize, _, _) in enumerate(programs):
        section = SECTION_INFO.unpack_from(data, header[12] + i * SECTION_INFO.size)
        if section != (base + offset, filesize, 1, 0, 0, 2 if kind == 1 else 0):
            raise ValueError(f"Invalid debug SELF section descriptor for program segment {i}")

    version = SCE_VERSION.unpack_from(data, header[13])
    native = SCE_VERSION.unpack_from(stock, stock_header[13])
    if (*version[:-2], version[-2] - base, version[-1]) != (
        *native[:-2], native[-2] - stock_header[5], native[-1]
    ):
        raise ValueError("Debug SELF SDK version header differs from the original layout")
    if data[header[8]:header[8] + 32] != stock[stock_header[8]:stock_header[8] + 32]:
        raise ValueError("Debug SELF application type or authority differs from the original")

    ctrl, ctrl_size = header[14:16]
    stock_ctrl = stock_header[14]
    if (ctrl_size != 112 or CONTROL.unpack_from(data, ctrl) != (1, 48, 1)
        or CONTROL.unpack_from(data, ctrl + 48) != (2, 64, 0)
        or data[ctrl:ctrl + 84] != stock[stock_ctrl:stock_ctrl + 84]
        or data[ctrl + 84:ctrl + 104] != sha1(elf).digest()):
        raise ValueError("Debug SELF control flags or ELF digest failed verification")
    # Retain the original supplemental bytes after the recomputed digest.
    return data[:ctrl + 104] + stock[stock_ctrl + 104:stock_ctrl + 112] + data[ctrl + 112:]


def prepare(source, original, output, fself, write):
    source, original, output, fself = (p.resolve() for p in (source, original, output, fself))
    disc = source / DISC
    if output.exists() or output == disc or disc in output.parents:
        raise ValueError("Choose a new hardware test directory outside the disc folder")
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    if (manifest.get("title_id"), manifest.get("app_version")) != (DISC, "01.00") or not VERSION.fullmatch(manifest.get("build", "")):
        raise ValueError("Expected a versioned BLJS10050 01.00 build")
    if {"movie_diagnostic", "intermission_diagnostic", "console_executable"}.intersection(manifest):
        raise ValueError("Use the production ELF build as the hardware test source")
    for folder in (disc, original):
        sfo = read_sfo((folder / SFO).read_bytes())
        if (sfo.get("TITLE_ID"), sfo.get("APP_VER")) != (DISC, "01.00"):
            raise ValueError(f"Expected a BLJS10050 01.00 disc folder at {folder}")

    elf = (disc / EBOOT).read_bytes()
    stock = (original / EBOOT).read_bytes()
    if sha256(stock).hexdigest() != STOCK_EBOOT_SHA256:
        raise ValueError("The supplied stock EBOOT does not match the project disc")
    payload = restore_version(elf, stock)
    print(f"Prepared BLJS10050 01.00 build {manifest['build']} for an fSELF-capable loader")
    if not write:
        return

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="hardware-build-", dir=output.parent) as temporary:
        working = Path(temporary)
        stage = working / "disc"
        input_elf = working / "prepared.elf"
        packaged = working / "EBOOT.BIN"
        input_elf.write_bytes(payload)
        subprocess.run([str(fself), input_elf.name, packaged.name], cwd=working, check=True)
        container = finalize_container(packaged.read_bytes(), payload, stock)
        linked = 0
        for file in disc.rglob("*"):
            if not file.is_file():
                continue
            relative = file.relative_to(disc)
            target = stage / DISC / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if relative == EBOOT:
                target.write_bytes(container)
            else:
                os.link(file, target)
                linked += 1
        manifest["console_executable"] = {
            "format": "debug APP SELF (fSELF)",
            "production_elf_sha256": sha256(elf).hexdigest(),
            "embedded_elf_sha256": sha256(payload).hexdigest(),
            "self_sha256": sha256(container).hexdigest(),
            "stock_metadata_source_sha256": STOCK_EBOOT_SHA256,
            "identical_other_disc_files": linked,
            "physical_console_tested": False,
        }
        (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)
    print(f"Verified the executable and {linked} other disc files in {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="production English build directory")
    parser.add_argument("original", type=Path, help="extracted stock BLJS10050 01.00 disc")
    parser.add_argument("output", type=Path, help="new hardware test directory")
    parser.add_argument("--fself", type=Path, required=True, help="path to the PSL1GHT fself executable")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        prepare(args.source, args.original, args.output, args.fself, args.write)
    except (OSError, ValueError, IndexError, struct.error, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
