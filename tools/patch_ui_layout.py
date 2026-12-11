"""Apply the Battlefield Record roster, Skill Up, and Pincer Attack layout fixes."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from arb import Archive
from build_xmb import GAME_ARCHIVE, write_archive
from text_xmb import HEADER, NODE, Xmb
from vwf import ELF_TEXT_BASE


SETTING = "game/lua/offset_setting.xmb"
SERIAL_DIGITS = "9810325476"
OBJECTIVE = "Wipe out foes. Save 50%+ of allies."
EBOOT = Path("PS3_GAME/USRDIR/EBOOT.BIN")
# Both native name drawing paths pass 4.0 to CAppText's spacing setter.
WINGMAN_SPACING = ((0x284228, 0x4BDD6C7D), (0x28A398, 0x4BDD0B0D))


def revise(table, edits, node, key, old, new):
    ref = table.strings[node]
    if (ref.key, ref.text) != (key, old):
        raise ValueError(f"Unexpected text or key at XMB node {node}")
    edits[node] = new


def skill_positions(data):
    Xmb(data)
    result = bytearray(data)
    _, version, node_start, count, *_ = HEADER.unpack_from(data)
    if version != 0x01030005 or count != 2476:
        raise ValueError("Unexpected setting table layout")
    # OFFSET.SKILL + 4 through +7 are the four Required EXP labels.
    for row in range(89, 93):
        address = node_start + (1 + row * 9) * NODE.size
        if (NODE.unpack_from(data, address) != (1, 3, 0x3DCBE50A)
                or NODE.unpack_from(data, address + 5 * NODE.size) != (6, 5, 0x42F00000)):
            raise ValueError(f"Unexpected Required EXP layout at row {row}")
        struct.pack_into(">f", result, address + 5 * NODE.size + 4, 158.0)
    return bytes(result)


def patch_assets(archive, original_tables):
    replacements = {SETTING: skill_positions(archive.read(archive.by_path[SETTING]))}
    for locale in ("jp", "kr", "us"):
        asset = f"game/language/lang_file_{locale}01.xmb"
        table = Xmb(archive.read(archive.by_path[asset]))
        stock = Xmb((original_tables / Path(asset).name).read_bytes())
        edits = {}
        revise(table, edits, 680, "3dcbe509", "Training", " Training")
        for node, digit in zip(range(1984, 2021, 4), SERIAL_DIGITS):
            # The serial renderer's fixed pitch and -10 tracking expect these
            # original full-width, tabular glyphs in both video modes.
            ref = stock.strings[node]
            if ref.text != chr(0xFF10 + int(digit)):
                raise ValueError(f"Unexpected stock serial glyph at {asset}:{node}")
            revise(table, edits, node, ref.key, digit, ref.text)
        replacements[asset] = table.relocate(edits)

        asset = f"game/language/lang_file_{locale}02.xmb"
        table = Xmb(archive.read(archive.by_path[asset]))
        old = "Defeat the enemy" if locale == "jp" else "Wipe out the enemy"
        edits = {}
        revise(table, edits, 2740, "b8506968", old + " and keep at least half of the allied force alive",
               OBJECTIVE)
        replacements[asset] = table.relocate(edits)
    return replacements


def wingman_spacing(elf):
    result = bytearray(elf)
    if elf[:6] != b"\x7fELF\x02\x02" or elf[0xFF1514 - ELF_TEXT_BASE:0xFF1518 - ELF_TEXT_BASE] != struct.pack(">f", 8.0):
        raise ValueError("Expected the BLJS10050 01.00 executable and its 8.0 constant")
    for address, setter_call in WINGMAN_SPACING:
        offset = address - ELF_TEXT_BASE
        if struct.unpack_from(">II", elf, offset) != (0xC0221714, setter_call):
            raise ValueError(f"Unexpected name spacing instructions at {address:#x}")
        # Load 8.0 from the existing TOC. The setter applies the text's scale.
        struct.pack_into(">I", result, offset, 0xC0229724)
    return result


def build(source, original_tables, destination, write):
    source, destination = source.resolve(), destination.resolve()
    if destination.exists() or source in destination.parents:
        raise ValueError("Choose a new versioned output directory outside the source build")
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    if (manifest["title_id"], manifest["app_version"], manifest["build"]) != ("BLJS10050", "01.00", "0.1.52"):
        raise ValueError("Expected the staged Battlefield Record 0.1.52 build")
    if destination.name != manifest["build"]:
        raise ValueError("Use the 0.1.52 directory name for the completed build")
    disc = source / "BLJS10050"
    executable = wingman_spacing((disc / EBOOT).read_bytes())
    with (disc / GAME_ARCHIVE).open("rb") as stream:
        archive = Archive(stream)
        replacements = patch_assets(archive, original_tables)
        for asset in sorted(replacements):
            print(f"Update {asset}", flush=True)
        print("Update the two native name spacing instructions", flush=True)
        if not write:
            return
        for locale in ("jp", "kr", "us"):
            manifest["translations"][f"game/language/lang_file_{locale}01.xmb"] -= len(SERIAL_DIGITS)
        manifest["vwf_sd_spacing"]["elf_sha256"] = sha256(executable).hexdigest()
        manifest["ui_layout"] = {"stock_serial_glyphs_per_locale": len(SERIAL_DIGITS), "wingman_spacing": 8.0,
                                 "skill_required_exp_offset": 158.0, "pincer_objective": OBJECTIVE}
        destination.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=destination.parent) as tmp:
            stage = Path(tmp) / destination.name
            for path in disc.rglob("*"):
                if not path.is_file():
                    continue
                relative = path.relative_to(disc)
                target = stage / disc.name / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                if relative == EBOOT:
                    target.write_bytes(executable)
                elif relative != GAME_ARCHIVE:
                    os.link(path, target)
            write_archive(archive, stage / disc.name / GAME_ARCHIVE, replacements)
            (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            stage.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("original_tables", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        build(args.source, args.original_tables, args.destination, args.write)
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
