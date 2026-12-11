"""Stage a versioned translation build with disc movies and runtime subtitles."""

import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import ImageFont

from arb import Archive
from movie_layout import read_mask
from movie_runtime_subtitles import (
    HEIGHT, VIDEO_START_PTS, WIDTH, caption_fonts, caption_masks, load_cues, overlay_executable,
)
from update_movies import DISC, VERSION


EXECUTABLE = Path("PS3_GAME/USRDIR/EBOOT.BIN")
MOVIE_ARCHIVES = tuple(EXECUTABLE.with_name(name) for name in ("movie.arb", "movie2.arb"))


def validate_clip(header, movie_path):
    if (header[:8], header[0x50:0x54]) != (b"PAMF0041", b"\0\0\0\x94"):
        raise ValueError(f"Unexpected PAMF header in {movie_path}")
    start = int.from_bytes(header[0x56:0x5C], "big")
    end = int.from_bytes(header[0x5C:0x62], "big")
    video_start = int.from_bytes(header[0x74:0x7A], "big")
    if start != VIDEO_START_PTS or video_start != start or end <= start:
        raise ValueError(f"Unsupported presentation timeline in {movie_path}")
    sequence = header.index(b"\0\0\1\xb3") + 4
    size = int.from_bytes(header[sequence:sequence + 3], "big")
    extension = header.index(b"\0\0\1\xb5", sequence) + 4
    if ((size >> 12, size & 4095) != (WIDTH, HEIGHT)
            or header[extension] >> 4 != 1 or header[extension + 1] & 14 != 10):
        raise ValueError(f"Expected progressive 720p MPEG-2 4:2:0 in {movie_path}")
    return (end - start) // 90


def disc_movies(stock):
    clips = {}
    for relative in MOVIE_ARCHIVES:
        with (stock / relative).open("rb") as stream:
            archive = Archive(stream)
            for entry in archive.entries:
                if not entry.path.endswith(".pam"):
                    continue
                if entry.path in clips:
                    raise ValueError(f"Duplicate disc movie {entry.path}")
                stream.seek(archive.data_start + entry.offset)
                header = stream.read(min(512 * 1024, entry.size))
                clips[entry.path] = validate_clip(header, entry.path)
    return clips


def validate_cues(movies, clips, previous):
    selected = {movie["movie"] for movie in movies.values()}
    replaced = {path for paths in previous["movie_replacements"].values() for path in paths}
    if len(selected) != len(movies) or selected != replaced or not selected <= clips.keys():
        raise ValueError("Cue paths must match every previously replaced disc movie")
    for movie in movies.values():
        duration = clips[movie["movie"]]
        previous_end = 0
        for row in movie["segments"]:
            start, end = row["start_ms"], row["end_ms"]
            if not previous_end <= start < end <= duration:
                raise ValueError(f"Invalid dialogue time in {movie['movie']}")
            if movie.get("portrait_dialogue") and "position" not in row:
                raise ValueError(f"Portrait cue needs coordinates in {movie['movie']}")
            previous_end = end
        for row in movie.get("cards", ()):
            if not 0 <= row["start_ms"] < row["end_ms"] <= duration:
                raise ValueError(f"Invalid card time in {movie['movie']}")


def fit_portrait_cues(movies, stock, font):
    fonts = caption_fonts(font)
    adjusted = 0
    for movie in movies.values():
        if not movie.get("portrait_dialogue"):
            continue
        mask = read_mask(stock, movie["movie"])
        if mask is None:
            raise ValueError(f"Missing portrait mask for {movie['movie']}")
        outside = mask < 245
        for row in movie["segments"]:
            for size in range(fonts["portrait"].size, 29, -1):
                candidate = {**row, "runtime_font_size": size}
                coverage, _ = caption_masks([("portrait", candidate)], fonts)
                if not (np.asarray(coverage, dtype=bool) & outside).any():
                    if size != fonts["portrait"].size:
                        row["runtime_font_size"] = size
                        adjusted += 1
                    break
            else:
                raise ValueError(f"Caption extends past its opaque panel in {movie['movie']}: {row['en']}")
    return adjusted


def prepare(source, stock, cues, font_path, output):
    disc = source / DISC
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    if (manifest["title_id"], manifest["app_version"]) != (DISC, "01.00"):
        raise ValueError("Expected the BLJS-10050 01.00 translation build")
    if not VERSION.fullmatch(output.name) or output.exists() or source in output.parents:
        raise ValueError("Choose a new version folder outside the source build")
    clips = disc_movies(stock)
    movies = load_cues(cues)
    validate_cues(movies, clips, manifest)
    executable = (disc / EXECUTABLE).read_bytes()
    font = ImageFont.truetype(str(font_path), 40)
    adjusted_portraits = fit_portrait_cues(movies, stock, font)
    patched, data_size = overlay_executable(executable, movies, font)
    manifest.pop("movie_replacements")
    manifest["build"] = output.name
    manifest["runtime_movie_subtitles"] = {
        "disc_movies": len(clips),
        "subtitled_movies": sorted(movie["movie"] for movie in movies.values()),
        "dialogue_cues": sum(len(movie["segments"]) for movie in movies.values()),
        "cards": sum(len(movie.get("cards", ())) for movie in movies.values()),
        "portrait_cues_resized_to_fit": adjusted_portraits,
        "code_and_data_bytes": data_size,
        "executable_growth_bytes": len(patched) - len(executable),
        "physical_console_tested": False,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="runtime-movies-", dir=output.parent) as temporary:
        stage = Path(temporary) / output.name
        for original in disc.rglob("*"):
            if not original.is_file():
                continue
            relative = original.relative_to(disc)
            target = stage / DISC / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if relative == EXECUTABLE:
                target.write_bytes(patched)
                continue
            if relative in MOVIE_ARCHIVES:
                original = stock / relative
            os.link(original, target)
        (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        for relative in MOVIE_ARCHIVES:
            if not (stage / DISC / relative).samefile(stock / relative):
                raise ValueError(f"Unable to verify the original {relative.name}")
        stage.rename(output)
    print(f"Staged {len(movies)} runtime-subtitled movies, {data_size:,} bytes of code and cue data")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="English build version folder")
    parser.add_argument("stock", type=Path, help="Extracted original disc folder containing PS3_GAME")
    parser.add_argument("cues", type=Path, help="Directory containing the English movie cue JSON files")
    parser.add_argument("output", type=Path, help="New 0.x.y build directory")
    parser.add_argument("--font", type=Path, default=Path("C:/Windows/Fonts/arial.ttf"))
    args = parser.parse_args()
    prepare(args.source.resolve(), args.stock.resolve(), args.cues, args.font, args.output.resolve())


if __name__ == "__main__":
    main()
