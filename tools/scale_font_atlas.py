"""Build G24's double-resolution BC3 pages without changing logical glyph metrics."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from arb import Archive, align
from build_xmb import GAME_ARCHIVE, write_archive
from replace_tsb_pages import DDS_HEADER_SIZE, compressed_payload, mip_size
from texture_tsb import Texture, textures


FONT_NAMES = ("font_g24", "font_g24_sd")


def encode_top_level(binary, page, texconv, folder):
    from PIL import Image

    width, height = page.width * 2, page.height * 2
    stem = f"page_{page.index:02d}"
    source = folder / f"{stem}.png"
    # Pillow filters RGBA with premultiplied alpha, preserving the original ink
    # and dark edge colors when the scaled page is sampled.
    bitmap = page.decode(binary).resize((width, height), Image.Resampling.LANCZOS)
    bitmap.save(source)
    process = subprocess.run([str(texconv), "-nologo", "-m", "1", "-f", "BC3_UNORM",
                              "-o", str(folder), str(source)], capture_output=True, text=True)
    if process.returncode:
        raise ValueError(f"BC3 conversion failed: {process.stdout}{process.stderr}")
    dds = source.with_suffix(".dds").read_bytes()
    top = Texture(page.index, 0, mip_size(width, height, 16), page.format, 1, width, height, 1, 0)
    try:
        return compressed_payload(dds, top)
    except ValueError:
        # Some DirectXTex releases default to a DX10 header for BC3_UNORM.
        # Accept that header only for a single ordinary, non-sRGB BC3 2D page.
        header = struct.pack("<II4s", 32, 4, b"DX10")
        dimensions = struct.unpack_from("<II", dds, 12)
        if (dds[:4] != b"DDS " or dds[76:88] != header or dimensions != (height, width)
                or struct.unpack_from("<I", dds, 28)[0] not in (0, 1)
                or struct.unpack_from("<4I", dds, DDS_HEADER_SIZE) != (77, 3, 0, 1)
                or len(dds) - DDS_HEADER_SIZE - 20 != top.size):
            raise
        return dds[DDS_HEADER_SIZE + 20:]


def scale_texture(bundle, texconv, folder):
    pages = textures(bundle)
    count = len(pages)
    offsets = struct.unpack_from(f">{count}I", bundle, 16)
    spans = struct.unpack_from(f">{count}I", bundle, 16 + 4 * count)
    output = bytearray(bundle[:offsets[0]])
    for page, offset, span in zip(pages, offsets, spans):
        expected_size = sum(mip_size(max(1, page.width >> level), max(1, page.height >> level), 16)
                            for level in range(page.mipmaps))
        if (page.format, page.mipmaps, page.depth, page.pitch, page.offset - offset) != (0x88, 11, 1, 0, 128):
            raise ValueError(f"Unexpected G24 page descriptor at index {page.index}")
        if (page.size != expected_size or span != align(128 + page.size, 128)
                or struct.unpack_from(">II", bundle, offset) != (0x01050000, align(page.size, 128))
                or any(bundle[page.offset + page.size:offset + span])):
            raise ValueError(f"Unexpected G24 page layout at index {page.index}")

        top_level = encode_top_level(bundle, page, texconv, folder)
        payload = top_level + bundle[page.offset:page.offset + page.size]
        position = len(output)
        descriptor = bytearray(bundle[offset:page.offset])
        struct.pack_into(">I", descriptor, 4, align(len(payload), 128))
        struct.pack_into(">I", descriptor, 20, len(payload))
        descriptor[25] = page.mipmaps + 1
        struct.pack_into(">HH", descriptor, 32, page.width * 2, page.height * 2)
        output.extend(descriptor)
        output.extend(payload)
        new_span = align(len(descriptor) + len(payload), 128)
        output.extend(bytes(position + new_span - len(output)))
        struct.pack_into(">I", output, 16 + 4 * page.index, position)
        struct.pack_into(">I", output, 16 + 4 * (count + page.index), new_span)
        print(f"  Page {page.index + 1}/{count}: {page.width * 2} x {page.height * 2}", flush=True)

    struct.pack_into(">I", output, 12, len(output))
    for original, scaled in zip(pages, textures(output)):
        if (scaled.width, scaled.height, scaled.mipmaps) != (original.width * 2, original.height * 2, 12):
            raise ValueError(f"Scaled page {original.index} has invalid dimensions")
        first_mip = scaled.offset + mip_size(scaled.width, scaled.height, 16)
        if output[first_mip:scaled.offset + scaled.size] != bundle[original.offset:original.offset + original.size]:
            raise ValueError(f"Scaled page {original.index} changed the original mip data")
    return output


def build(source, output, texconv, write):
    source, output, texconv = (path.resolve() for path in (source, output, texconv))
    if not texconv.is_file() or output.exists() or source in output.parents or output.name != "0.1.53":
        raise ValueError("Choose a new 0.1.53 build directory and an existing texconv executable")
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    if (manifest["title_id"], manifest["app_version"], manifest["build"]) != ("BLJS10050", "01.00", "0.1.52"):
        raise ValueError("Expected the Battlefield Record 0.1.52 production build")
    disc = source / "BLJS10050"
    with (disc / GAME_ARCHIVE).open("rb") as stream:
        archive = Archive(stream)
        sources = {}
        for name in FONT_NAMES:
            stem = f"game/language/{name}"
            table = archive.read(archive.by_path[f"{stem}.bin"])
            asset = f"{stem}.tsb"
            bundle = archive.read(archive.by_path[asset])
            pages = textures(bundle)
            tail, count = struct.unpack_from("<II", table, 16)
            logical_dimensions = list(struct.iter_unpack("<HH", table[tail:]))
            if count != len(pages) or logical_dimensions != [(p.width, p.height) for p in pages]:
                raise ValueError(f"Unexpected font coordinate table for {name}")
            sources[asset] = bundle
            print(f"{name}: {len(pages)} pages, {table[6] * 2} x {table[7] * 2} texels per glyph cell", flush=True)
        if not write:
            return
        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output.parent, prefix="font-build-") as working:
            scratch = Path(working)
            replacements = {}
            manifest["font_atlas_2x"] = {}
            for asset, bundle in sources.items():
                print(asset, flush=True)
                converter_folder = scratch / Path(asset).stem
                converter_folder.mkdir()
                patch = scale_texture(bundle, texconv, converter_folder)
                replacements[asset] = patch
                manifest["font_atlas_2x"][asset] = {
                    "stock_bytes": len(bundle), "scaled_bytes": len(patch), "sha256": sha256(patch).hexdigest(),
                }
            stage = scratch / output.name
            new_disc = stage / disc.name
            for file in disc.rglob("*"):
                if file.is_file():
                    relative = file.relative_to(disc)
                    target = new_disc / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if relative != GAME_ARCHIVE:
                        os.link(file, target)
            write_archive(archive, new_disc / GAME_ARCHIVE, replacements)
            manifest["build"] = output.name
            (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            stage.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--texconv", required=True, type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        build(args.source, args.output, args.texconv, args.write)
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
