"""Build a local version with reviewed Battlefield Record media."""

import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import re
import shutil
import struct
from tempfile import TemporaryDirectory

from arb import Archive
from movie_archive import checked_movie_size, movie_replacements, repack_movie_archive
from ps3_disc import read_sfo
from replace_tsb_pages import replace_pages


VERSION = re.compile(r"0\.\d+\.\d+")
DISC = "BLJS10050"
GAME_ARCHIVE = Path("PS3_GAME/USRDIR/game.arb")
AUTOPLAY_ARCHIVE = Path("PS3_GAME/USRDIR/movie.arb")
AUTOPLAY_SLOT = "movie/s_evc_98_008.pam"
SAVE_ARCHIVE = re.compile(
    r"game/content_info/save_data/ci_savedata_(?:freemission_[emz]|scenario_[ez]|system)\.arb"
)
SHELL_IMAGES = frozenset(Path("PS3_GAME") / name for name in (
    "ICON0.PNG", "PIC0.PNG", "PIC2.PNG", "USRDIR/cache_info/icon0.png",
))


def texture_replacements(source, requests, manifest):
    grouped = {}
    for name, page, path in requests:
        if not name.endswith(".tsb"):
            raise ValueError(f"Expected a TSB member name: {name}")
        grouped.setdefault(name, []).append((int(page), Path(path).read_bytes()))

    payloads = {}
    cumulative = manifest.setdefault("texture_pages", {})
    with source.open("rb") as stream:
        archive = Archive(stream)
        for name, pages in grouped.items():
            entry = archive.by_path[name]
            overlaps = any(
                other != entry and entry.offset < other.offset + other.size
                and other.offset < entry.offset + entry.size
                for other in archive.entries
            )
            if overlaps:
                raise ValueError(f"TSB member overlaps another archive entry: {name}")
            print(f"{name}", flush=True)
            payloads[name] = replace_pages(archive.read(entry), pages)
            cumulative[name] = sorted(set(cumulative.get(name, [])) | {page for page, _ in pages})
    return payloads


def checked_png(original, replacement, name):
    from PIL import Image

    with Image.open(BytesIO(original)) as image:
        expected = (image.format, image.size, image.mode)
    with Image.open(BytesIO(replacement)) as image:
        if (image.format, image.size, image.mode) != expected or image.format != "PNG":
            raise ValueError(f"{name} needs a PNG with the original dimensions and color mode")
        image.verify()
    return replacement


def replace_save_icon(binary, replacement, name):
    archive = Archive(BytesIO(binary))
    icon, = (entry for entry in archive.entries if entry.path.endswith("/icon0.png"))
    checked_png(archive.read(icon), replacement, icon.path)
    if len(replacement) > icon.size:
        raise ValueError(f"{name} icon exceeds its original archive slot")
    updated = bytearray(binary)
    start = archive.data_start + icon.offset
    updated[start:start + icon.size] = replacement.ljust(icon.size, b"\0")
    struct.pack_into(">I", updated, icon.record + 4, len(replacement))

    result = Archive(BytesIO(updated))
    if result.size != archive.size or result.data_start != archive.data_start:
        raise ValueError(f"{name} archive layout changed")
    for path, original in archive.by_path.items():
        patched = result.by_path[path]
        if path == icon.path:
            if patched.offset != icon.offset or result.read(patched) != replacement:
                raise ValueError(f"{name} icon failed archive readback")
        elif patched != original or archive.read(original) != result.read(patched):
            raise ValueError(f"{name} changed the neighboring member {path}")
    return updated, icon.path


def replace_game_members(source, target, payloads):
    shutil.copyfile(source, target)
    with target.open("r+b") as stream:
        archive = Archive(stream)
        for name, payload in payloads.items():
            entry = archive.by_path[name]
            if len(payload) != entry.size:
                raise ValueError(f"Replacement changes the archive member size: {name}")
            if any(other != entry and entry.offset < other.offset + other.size
                   and other.offset < entry.offset + entry.size for other in archive.entries):
                raise ValueError(f"Replacement overlaps another archive member: {name}")
            stream.seek(archive.data_start + entry.offset)
            stream.write(payload)
    with target.open("rb") as stream:
        archive = Archive(stream)
        for name, payload in payloads.items():
            if archive.read(archive.by_path[name]) != payload:
                raise ValueError(f"Archive member failed readback: {name}")


def prepare(source, output, requests, preview, textures=(), save_icons=(), shell_images=()):
    if not VERSION.fullmatch(output.name) or output.exists():
        raise ValueError("Choose a new output directory named 0.x.y")
    if source == output or source in output.parents:
        raise ValueError("Place the output outside the source build")

    disc = source / DISC
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    sfo = read_sfo((disc / "PS3_GAME/PARAM.SFO").read_bytes())
    if (sfo.get("TITLE_ID"), sfo.get("APP_VER")) != (DISC, "01.00"):
        raise ValueError("Expected a BLJS-10050 01.00 build")
    if "movie_diagnostic" in manifest or "intermission_diagnostic" in manifest:
        raise ValueError("Use a production build as the source")
    manifest["build"] = output.name
    if preview:
        with (disc / AUTOPLAY_ARCHIVE).open("rb") as stream:
            archive = Archive(stream)
            checked_movie_size(archive, archive.by_path[AUTOPLAY_SLOT], preview)
        manifest["movie_diagnostic"] = {"slot": AUTOPLAY_SLOT, "preview": preview.name}
        return disc, {AUTOPLAY_ARCHIVE: {AUTOPLAY_SLOT: preview}}, manifest

    replacements = movie_replacements(disc, requests) if requests else {}
    cumulative = manifest.setdefault("movie_replacements", {})
    for path, edits in replacements.items():
        prior = cumulative.get(path.name, [])
        cumulative[path.name] = list(dict.fromkeys([*prior, *edits]))
    if textures:
        replacements[GAME_ARCHIVE] = texture_replacements(disc / GAME_ARCHIVE, textures, manifest)
    if save_icons:
        edited_icons = manifest.setdefault("save_icons", {})
        game_members = replacements.setdefault(GAME_ARCHIVE, {})
        with (disc / GAME_ARCHIVE).open("rb") as stream:
            archive = Archive(stream)
            for name, path in save_icons:
                if not SAVE_ARCHIVE.fullmatch(name) or name in game_members:
                    raise ValueError(f"Invalid or duplicate save-data archive: {name}")
                member = archive.by_path[name]
                game_members[name], edited_icons[name] = replace_save_icon(
                    archive.read(member), Path(path).read_bytes(), name
                )
    if shell_images:
        edited_images = set(manifest.get("disc_images", []))
        for name, path in shell_images:
            relative = Path(name)
            if relative not in SHELL_IMAGES or relative in replacements:
                raise ValueError(f"Invalid or duplicate PS3 shell image: {name}")
            replacements[relative] = checked_png(
                (disc / relative).read_bytes(), Path(path).read_bytes(), name
            )
            edited_images.add(relative.as_posix())
        manifest["disc_images"] = sorted(edited_images)
    return disc, replacements, manifest


def write_build(disc, output, replacements, manifest):
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="media-build-", dir=output.parent) as temporary:
        stage = Path(temporary) / output.name
        staged_disc = stage / DISC
        for file in disc.rglob("*"):
            if not file.is_file():
                continue
            relative = file.relative_to(disc)
            target = staged_disc / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if relative not in replacements:
                os.link(file, target)
                continue
            if relative == GAME_ARCHIVE:
                replace_game_members(file, target, replacements[relative])
            elif relative in SHELL_IMAGES:
                target.write_bytes(replacements[relative])
                if target.read_bytes() != replacements[relative]:
                    raise ValueError(f"Shell image failed readback: {relative}")
            else:
                repack_movie_archive(file, target, replacements[relative])
            print(f"Verified {relative.name}", flush=True)
        (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="existing version folder containing build.json")
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--movie", nargs=2, action="append", metavar=("ARCHIVE", "PAMF"))
    mode.add_argument("--preview", type=Path, metavar="PAMF", help="test a movie using the title autoplay slot")
    parser.add_argument("--texture", nargs=3, action="append", default=[], metavar=("TSB", "PAGE", "DDS"))
    parser.add_argument("--save-icon", nargs=2, action="append", default=[], metavar=("SAVE_ARB", "PNG"))
    parser.add_argument("--disc-image", nargs=2, action="append", default=[], metavar=("DISC_PATH", "PNG"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    has_artwork = args.texture or args.save_icon or args.disc_image
    if args.preview and has_artwork:
        parser.error("--preview cannot be combined with artwork replacements")
    if not (args.movie or args.preview or has_artwork):
        parser.error("provide at least one movie or artwork replacement")
    try:
        output = args.output.resolve()
        disc, replacements, manifest = prepare(
            args.source.resolve(), output, args.movie, args.preview, args.texture,
            args.save_icon, args.disc_image
        )
        for path, edits in replacements.items():
            if path in SHELL_IMAGES:
                print(f"Replace {path.as_posix()}", flush=True)
            else:
                for name in edits:
                    print(f"Replace {path.name} entry {name}", flush=True)
        if args.write:
            write_build(disc, output, replacements, manifest)
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
