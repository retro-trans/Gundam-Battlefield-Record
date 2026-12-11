"""Revise caption times in a versioned build without regenerating caption artwork."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from build_runtime_movies import EXECUTABLE, disc_movies
from movie_runtime_subtitles import (
    NAME_SLOT, PROGRAM_HEADER, PT_LOAD, VIDEO_START_PTS, caption_intervals,
)
from update_movies import DISC, VERSION


CUE = struct.Struct(">III")
DIRECTORY_ENTRY = struct.Struct(">20sI")


def cue_ticks(ms):
    return VIDEO_START_PTS + ms * 90


def read_cues(path):
    movie = json.loads(path.read_text(encoding="utf-8"))
    if movie.get("schema") != 1:
        raise ValueError(f"Unsupported subtitle schema in {path}")
    return movie


def event_artwork(events):
    return [(style, {key: value for key, value in row.items() if key not in ("start_ms", "end_ms")})
            for style, row in events]


def cue_data_offset(executable, filename):
    if executable[:6] != b"\x7fELF\x02\x02":
        raise ValueError("Expected the big-endian production ELF")
    header_start = struct.unpack_from(">Q", executable, 32)[0]
    header_size = struct.unpack_from(">H", executable, 54)[0]
    kind, flags, offset, address, _, size, memory_size, _ = PROGRAM_HEADER.unpack_from(
        executable, header_start + 2 * header_size)
    if (kind, flags) != (PT_LOAD, 4) or not (0 < size == memory_size <= len(executable) - offset):
        raise ValueError("Runtime caption segment is missing or truncated")
    limit = offset + size
    name = filename.encode("ascii")
    for directory_offset in range(offset, limit - NAME_SLOT + 1, NAME_SLOT):
        slot_name, pointer = DIRECTORY_ENTRY.unpack_from(executable, directory_offset)
        if slot_name.rstrip(b"\0") == name:
            return offset + pointer - address, offset, limit, address
        if not slot_name.strip(b"\0"):
            break
    raise ValueError(f"Movie missing from the runtime caption directory: {filename}")


def retime(executable, original, revised, duration):
    old_slots = list(caption_intervals(original))
    new_slots = list(caption_intervals(revised))
    if len(old_slots) != len(new_slots):
        raise ValueError("Rebuild the overlay to change how captions overlap")
    filename = Path(original["movie"]).name
    first, offset, limit, address = cue_data_offset(executable, filename)
    end = first + len(old_slots) * CUE.size
    if not offset <= first < end <= limit - CUE.size or CUE.unpack_from(executable, end)[0] != 0xFFFFFFFF:
        raise ValueError("Subtitle cue table does not match the source JSON")
    result = bytearray(executable)
    changes = []
    for index, (before, after) in enumerate(zip(old_slots, new_slots)):
        start, finish, events = after
        if not 0 <= start < finish <= duration or event_artwork(before[2]) != event_artwork(events):
            raise ValueError(f"Caption {index + 1} changes artwork or exceeds the movie timeline")
        location = first + index * CUE.size
        old_start, old_finish, bitmap = CUE.unpack_from(executable, location)
        if (old_start, old_finish) != tuple(map(cue_ticks, before[:2])) or not address <= bitmap < address + limit - offset:
            raise ValueError(f"Caption {index + 1} does not match the built cue table")
        if before[:2] != after[:2]:
            struct.pack_into(">II", result, location, cue_ticks(start), cue_ticks(finish))
            changes.append({"slot": index, "old_ms": before[:2], "new_ms": after[:2], "elf_offset": location})
    if not changes:
        raise ValueError("No caption times changed")
    return result, changes


def prepare(source, stock, original, revised, output, write):
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    runtime = manifest.get("runtime_movie_subtitles", {})
    if ((manifest.get("title_id"), manifest.get("app_version")) != (DISC, "01.00")
            or {"movie_diagnostic", "intermission_diagnostic", "console_executable"}.intersection(manifest)
            or not VERSION.fullmatch(output.name) or output.exists() or source in output.parents):
        raise ValueError("Use a production BLJS10050 build and a new version directory")
    before, after = read_cues(original), read_cues(revised)
    movie = before["movie"]
    if movie != after["movie"] or movie not in runtime.get("subtitled_movies", ()):
        raise ValueError("Both cue files must describe the same subtitled disc movie")
    executable = (source / DISC / EXECUTABLE).read_bytes()
    patched, changes = retime(executable, before, after, disc_movies(stock)[movie])
    print(movie)
    for change in changes:
        print(f"Cue {change['slot'] + 1}: {change['old_ms']} -> {change['new_ms']} ms")
    if not write:
        return
    manifest["build"] = output.name
    runtime.setdefault("retimed_movies", {})[movie] = changes
    digest = sha256(patched).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="retimed-movies-", dir=output.parent) as temporary:
        stage = Path(temporary) / output.name
        for path in (source / DISC).rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(source / DISC)
            target = stage / DISC / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if relative == EXECUTABLE:
                target.write_bytes(patched)
                if sha256(target.read_bytes()).hexdigest() != digest:
                    raise ValueError("Retimed executable failed readback")
            else:
                os.link(path, target)
        (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)
    print(f"Verified retimed executable SHA-256 {digest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("stock", type=Path)
    parser.add_argument("original_cues", type=Path)
    parser.add_argument("revised_cues", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        prepare(args.source.resolve(), args.stock.resolve(), args.original_cues, args.revised_cues,
                args.output.resolve(), args.write)
    except (KeyError, OSError, ValueError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
