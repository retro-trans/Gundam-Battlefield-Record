"""Relocate reviewed XMB text and build a local Battlefield Record test disc folder."""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from arb import Archive
from movie_archive import movie_replacements, repack_movie_archive
from ps3_disc import read_sfo, replace_sfo_text
from strip_jp import read_translations
from text_elf import scan as scan_executable
from text_xmb import JAPANESE, Xmb
from vwf import enable as enable_vwf


GAME_ARCHIVE = Path("PS3_GAME/USRDIR/game.arb")
EBOOT = Path("PS3_GAME/USRDIR/EBOOT.BIN")
SFO = Path("PS3_GAME/PARAM.SFO")
JOLIET_STOCK_NAMES = {
    Path("PS3_GAME/USRDIR", name).as_posix().casefold(): Path("PS3_GAME/USRDIR", name)
    for name in (
        "aei_main.aei",
        "browser.self",
        "movie.arb",
        "sdata_arb.sdat",
        "stream.arb",
        "cache_info/aei_cache.sdat",
        "cache_info/cii_game.cii",
        "cache_info/icon0.png",
        "cache_info/icon1.pam",
        "cache_info/pic1.png",
    )
}
REGIONAL = re.compile(r"(.*/lang_file_)jp(.*\.xmb)")
REGIONAL_TARGET = re.compile(r"game/language/lang_file_(kr|us)(\d{2}(?:_\d{4})?\.xmb)")
LANGUAGE_TARGET = re.compile(r"game/language/lang_file_(jp|kr|us)(\d{2}(?:_\d{4})?\.xmb)")
COMMON_TABLES = {f"lang_file_{locale}00.xmb" for locale in ("jp", "kr", "us")}
PLACEHOLDER = re.compile(r"%(?:\d+\$)?[-+#0 ]*\d*(?:\.\d+)?[a-zA-Z%]|\{[a-zA-Z0-9_]+\}|<[^>]+>|\$[\w]+")
MAIN_TABLE_PLACEHOLDERS = {
    "game/language/lang_file_kr00.xmb": {"ハングル"},
    "game/language/lang_file_us00.xmb": {"AAA", "AAB"},
}


def controls(text):
    return PLACEHOLDER.findall(text), [ch for ch in text if ord(ch) < 32]


def combined_translations(paths):
    combined = defaultdict(dict)
    for path in paths:
        for asset, rows in read_translations(path)["files"].items():
            merged = combined[asset]
            for node, english in rows.items():
                if node in merged and merged[node] != english:
                    raise ValueError(f"Conflicting translation in {path.name} at {asset}:{node}")
                merged[node] = english
    return combined


def read_regional_overrides(paths, english_revisions=False):
    overrides = defaultdict(dict)
    target = LANGUAGE_TARGET if english_revisions else REGIONAL_TARGET
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["schema"] != 1:
            raise ValueError(f"Unsupported regional override schema in {path.name}")
        for asset, rows in data["files"].items():
            if not target.fullmatch(asset):
                raise ValueError(f"Unexpected language table in {path.name}: {asset}")
            for node, row in rows.items():
                key, source, en = row["key"], row["source"], row["en"]
                if (not node.isdecimal() or not isinstance(key, str) or not re.fullmatch(r"[0-9a-f]{8}", key)
                        or not isinstance(source, str)
                        or not isinstance(en, str) or not en.strip() or JAPANESE.search(en)
                        or "\0" in en or controls(source) != controls(en)):
                    raise ValueError(f"Invalid language replacement at {asset}:{node}")
                if (english_revisions and (not source.strip() or JAPANESE.search(source))
                        or not english_revisions and not source.isascii()):
                    raise ValueError(f"Invalid expected text at {asset}:{node}")
                index = int(node)
                if index in overrides[asset]:
                    raise ValueError(f"Duplicate regional override at {asset}:{node}")
                overrides[asset][index] = row
    return overrides


def regional_edits(archive, overrides, tables):
    edits = {}
    for asset, rows in overrides.items():
        if asset not in tables:
            tables[asset] = Xmb(archive.read(archive.by_path[asset]))
        edits[asset] = {}
        for node, row in rows.items():
            ref = tables[asset].strings[node]
            if ref.key != row["key"] or ref.text not in (row["source"], row["en"]):
                raise ValueError(f"Regional override source mismatch at {asset}:{node}")
            if ref.text != row["en"]:
                edits[asset][node] = row["en"]
    return edits


def table_payloads(tables, edits):
    payloads = {}
    for asset, rows in edits.items():
        if rows:
            table = tables[asset]
            # The HUD needs the main language table's original string pool layout.
            payloads[asset] = table.repack(rows) if Path(asset).name in COMMON_TABLES else table.relocate(rows)
    return payloads


def replacements_for(archive, translations, overrides=None):
    overrides = overrides or {}
    tables = {}
    edits = defaultdict(dict)
    skipped = []
    for asset, rows in translations.items():
        table = Xmb(archive.read(archive.by_path[asset]))
        tables[asset] = table
        for index, english in rows.items():
            node = int(index)
            original = table.strings[node].text
            if not JAPANESE.search(original) or controls(original) != controls(english):
                raise ValueError(f"Japanese source or control token mismatch at {asset}:{node}")
            edits[asset][node] = english

    for asset, rows in regional_edits(archive, overrides, tables).items():
        for node, english in rows.items():
            if node in edits[asset] and edits[asset][node] != english:
                raise ValueError(f"Conflicting regional translation at {asset}:{node}")
            edits[asset][node] = english

    for asset in translations:
        regional = REGIONAL.fullmatch(asset)
        if not regional:
            continue
        table = tables[asset]
        for language in ("kr", "us"):
            other = f"{regional[1]}{language}{regional[2]}"
            if other not in archive.by_path:
                continue
            other_table = tables.get(other)
            if other_table is None:
                other_table = Xmb(archive.read(archive.by_path[other]))
                tables[other] = other_table
            by_key = defaultdict(list)
            for ref in other_table.strings.values():
                by_key[ref.key].append(ref)
            placeholders = MAIN_TABLE_PLACEHOLDERS.get(other, ())
            for node, english in edits[asset].items():
                ref = table.strings[node]
                candidates = by_key[ref.key]
                matches = [candidate.node for candidate in candidates if candidate.text == ref.text]
                if not matches and len(candidates) == 1:
                    candidate = candidates[0]
                    if candidate.text in placeholders and controls(candidate.text) == controls(english):
                        matches = [candidate.node]
                if len(matches) == 1:
                    if str(matches[0]) not in translations.get(other, {}) and matches[0] not in overrides.get(other, {}):
                        edits[other][matches[0]] = english
                elif len(candidates) != 1 or candidates[0].node not in edits[other]:
                    skipped.append(f"{other} for source node {node}")

    counts = {asset: len(rows) for asset, rows in edits.items() if rows}
    return table_payloads(tables, edits), counts, skipped


def write_archive(archive, rebuilt, replacements):
    with rebuilt.open("xb") as out:
        archive.write_relocated(out, replacements)
    with rebuilt.open("rb") as stream:
        verified = Archive(stream)
        if len(archive.entries) != len(verified.entries) or archive.data_start != verified.data_start:
            raise ValueError("Archive directory layout changed")
        for before, after in zip(archive.entries, verified.entries):
            if before.name != after.name or before.record != after.record:
                raise ValueError(f"Archive entry changed identity: {before.name}")
            if before.path in replacements and verified.read(after) != replacements[before.path]:
                raise ValueError(f"Archive failed write verification: {before.name}")
            if before.path not in replacements and (before.offset, before.size) != (after.offset, after.size):
                raise ValueError(f"Untouched archive entry changed: {before.name}")


def replace_system_text(original, executable, path):
    english = read_translations(path)["files"]
    if set(english) != {"EBOOT.elf"}:
        raise ValueError("Expected EBOOT.elf system dialog translations")
    texts = {row["address"]: row for row in scan_executable(original, ("utf-8",))}
    executable = bytearray(executable)
    for address, text in english["EBOOT.elf"].items():
        target = texts.get(int(address))
        if target is None or controls(target["jp"]) != controls(text):
            raise ValueError(f"Unexpected system text or control token mismatch at {int(address):#x}")
        english_bytes = text.encode("utf-8")
        if len(english_bytes) > target["bytes"]:
            raise ValueError(f"System translation exceeds its original allocation at {int(address):#x}")
        start = target["offset"]
        end = start + target["bytes"] + 1
        if executable[start:end] != original[start:end]:
            raise ValueError(f"Executable patch overlaps system text at {int(address):#x}")
        executable[start:end] = english_bytes.ljust(end - start, b"\0")
    return bytes(executable), len(english["EBOOT.elf"])


def build(args, overrides=None):
    overrides = overrides or {}
    original_sfo = (args.disc / SFO).read_bytes()
    fields = read_sfo(original_sfo)
    if (fields.get("TITLE_ID"), fields.get("APP_VER")) != ("BLJS10050", "01.00"):
        raise ValueError("Expected the BLJS-10050 01.00 disc")
    english = combined_translations(args.translation)
    movies = movie_replacements(args.disc, args.movie)
    for path, edits in movies.items():
        for entry in edits:
            print(f"Replace {path.name} entry {entry}")
    patched_sfo = None
    if args.title:
        patched_sfo = replace_sfo_text(original_sfo, {"TITLE": args.title})
        if read_sfo(patched_sfo) != {**fields, "TITLE": args.title}:
            raise ValueError("Localized PARAM.SFO failed validation")
        print(f"Localize the PS3 menu title to {args.title}")
    patched_elf = None
    system_count = 0
    if args.vwf_elf:
        original_elf = args.vwf_elf.read_bytes()
        patched_elf = enable_vwf(original_elf)
        if args.system_translation:
            patched_elf, system_count = replace_system_text(original_elf, patched_elf, args.system_translation)
            print(f"Include {system_count} hardcoded system strings")
    if patched_elf:
        print("Include the ASCII variable-width font executable for RPCS3")
    with (args.disc / GAME_ARCHIVE).open("rb") as original:
        archive = Archive(original)
        replacements, counts, skipped = replacements_for(archive, english, overrides)
        authored = sum(map(len, english.values())) + sum(map(len, overrides.values()))
        print(f"{authored} authored rows, {sum(counts.values())} replacements across {len(replacements)} tables")
        for asset, count in counts.items():
            print(f"{count:4d} {asset} +{len(replacements[asset])-archive.by_path[asset].size} bytes")
        for target in skipped:
            print(f"Regional match needs review: {target}")
        if not args.write:
            return
        args.output.mkdir(parents=True, exist_ok=False)
        disc_out = args.output / "BLJS10050"
        for source in args.disc.rglob("*"):
            path = source.relative_to(args.disc)
            if source.is_file() and path != GAME_ARCHIVE and path not in movies:
                # The game expects the original Joliet names in the extracted folder.
                target = disc_out / JOLIET_STOCK_NAMES.get(path.as_posix().casefold(), path)
                target.parent.mkdir(parents=True, exist_ok=True)
                if path == EBOOT and patched_elf:
                    target.write_bytes(patched_elf)
                elif path == SFO and patched_sfo:
                    target.write_bytes(patched_sfo)
                elif args.link_stock:
                    os.link(source, target)
                else:
                    shutil.copyfile(source, target)
        for path, edits in movies.items():
            repack_movie_archive(args.disc / path, disc_out / path, edits)
        write_archive(archive, disc_out / GAME_ARCHIVE, replacements)
        manifest = {"title_id": "BLJS10050", "app_version": "01.00", "build": args.output.name,
                    "translations": counts, "regional_matches_pending": skipped,
                    "system_strings": system_count,
                    "localized_disc_title": args.title,
                    "ascii_variable_width_font": patched_elf is not None,
                    "target": "RPCS3" if patched_elf else "PS3 disc folder"}
        if movies:
            manifest["movie_replacements"] = {path.name: list(edits) for path, edits in movies.items()}
        (args.output / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def update_build(source, output, overrides, write, english_revisions=False):
    source, output = source.resolve(), output.resolve()
    if output.exists() or source in output.parents:
        raise ValueError("Choose a new output directory outside the source build")
    disc = source / "BLJS10050"
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    sfo = read_sfo((disc / SFO).read_bytes())
    if ((sfo.get("TITLE_ID"), sfo.get("APP_VER")) != ("BLJS10050", "01.00")
            or {"movie_diagnostic", "intermission_diagnostic", "console_executable"}.intersection(manifest)):
        raise ValueError("Expected a production BLJS-10050 01.00 build")
    with (disc / GAME_ARCHIVE).open("rb") as original:
        archive = Archive(original)
        tables = {}
        edits = regional_edits(archive, overrides, tables)
        replacements = table_payloads(tables, edits)
        edit_type = "English revisions" if english_revisions else "regional overrides"
        for asset in replacements:
            print(f"{len(edits[asset]):4d} {edit_type} in {asset}", flush=True)
        if not replacements:
            print(f"All {edit_type} already match this build", flush=True)
            return
        if not write:
            return
        pending = []
        for record in manifest["regional_matches_pending"]:
            asset, node = record.split(" for source node ")
            if english_revisions or asset not in replacements:
                pending.append(record)
                continue
            _, suffix = REGIONAL_TARGET.fullmatch(asset).groups()
            jp_asset = f"game/language/lang_file_jp{suffix}"
            if jp_asset not in tables:
                tables[jp_asset] = Xmb(archive.read(archive.by_path[jp_asset]))
            jp_key = tables[jp_asset].strings[int(node)].key
            if jp_key not in {tables[asset].strings[index].key for index in edits[asset]}:
                pending.append(record)
        manifest["regional_matches_pending"] = pending
        manifest["build"] = output.name
        if not english_revisions:
            for asset in replacements:
                counts = manifest["translations"]
                counts[asset] = counts.get(asset, 0) + len(edits[asset])

        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="text-build-", dir=output.parent) as temporary:
            stage = Path(temporary) / output.name
            new_disc = stage / disc.name
            for path in disc.rglob("*"):
                if path.is_file():
                    relative = path.relative_to(disc)
                    target = new_disc / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if relative != GAME_ARCHIVE:
                        os.link(path, target)
            write_archive(archive, new_disc / GAME_ARCHIVE, replacements)
            (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            stage.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("translation", type=Path, nargs="*", help="reviewed English translation JSON files")
    parser.add_argument("output", type=Path)
    overrides_group = parser.add_mutually_exclusive_group()
    overrides_group.add_argument("--regional-overrides", type=Path, action="append", default=[],
                                 help="reviewed replacements for exact KR or US stock text")
    overrides_group.add_argument("--english-revisions", type=Path, action="append", default=[],
                                 help="reviewed replacements for exact English strings in an existing build")
    parser.add_argument("--update-build", action="store_true",
                        help="apply reviewed replacements on top of an existing build directory")
    parser.add_argument("--vwf-elf", type=Path, help="include VWF using this original decrypted executable")
    parser.add_argument("--system-translation", type=Path, help="reviewed UTF-8 system strings for the decrypted ELF")
    parser.add_argument("--title", help="localize the PS3 game list title in PARAM.SFO")
    parser.add_argument("--movie", nargs=2, action="append", default=[], metavar=("ARCHIVE", "PAMF"),
                        help="repack movie.arb or movie2.arb with a verified local PAMF replacement")
    parser.add_argument("--link-stock", action="store_true", help="hardlink unmodified files for a local test build")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"0\.\d+\.\d+", args.output.name):
        parser.error("Use 0.x.y for the build directory name")
    if args.system_translation and not args.vwf_elf:
        parser.error("Provide the original decrypted executable with --vwf-elf for system strings")
    if args.update_build:
        if not (args.regional_overrides or args.english_revisions) or args.translation or args.vwf_elf or args.title or args.movie or args.link_stock:
            parser.error("Use --update-build with reviewed replacements and an existing version directory")
    elif args.english_revisions:
        parser.error("Use --english-revisions with --update-build")
    elif not args.translation:
        parser.error("Provide at least one reviewed English translation JSON file")
    try:
        revisions = bool(args.english_revisions)
        overrides = read_regional_overrides(args.english_revisions or args.regional_overrides, revisions)
        if args.update_build:
            update_build(args.disc, args.output, overrides, args.write, revisions)
        else:
            build(args, overrides)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
