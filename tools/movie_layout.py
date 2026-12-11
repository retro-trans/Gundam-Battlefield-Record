"""Check rendered subtitles against the Battlefield Record movie masks."""

import argparse
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from arb import Archive
from movie_subtitles import rendering_script
from text_xmb import Xmb


MOVIE_LIST = "game/evc/movie_list.xmb"
USRDIR = Path("PS3_GAME/USRDIR")
WIDTH, HEIGHT = 1280, 720


def read_mask(disc, movie):
    movie_path = PurePosixPath(movie)
    folder = movie_path.parent
    if folder.as_posix() not in {"movie", "movie2"}:
        raise ValueError("Expected a movie/ or movie2/ asset path")
    with (disc / USRDIR / "game.arb").open("rb") as stream:
        source = Archive(stream)
        rows = Xmb(source.read(source.by_path[MOVIE_LIST])).strings
    matches = [rows[node + 1].text for node, ref in rows.items() if ref.text == movie_path.name]
    with (disc / USRDIR / (folder.name + ".arb")).open("rb") as stream:
        source = Archive(stream)
        if movie_path.as_posix() not in source.by_path:
            raise ValueError(f"No movie at {movie_path}")
        if not matches or matches == ["NULL"]:
            return None
        mask, = matches
        if PurePosixPath(mask).name != mask:
            raise ValueError("Unexpected mask path")
        data = source.read(source.by_path[(folder / mask).as_posix()])
    if len(data) != WIDTH * HEIGHT:
        raise ValueError("Expected the movie's 1280 × 720 8-bit opacity mask")
    return np.frombuffer(data, np.uint8).reshape(HEIGHT, WIDTH)


def caption_bounds(folder, timestamp):
    ffmpeg = [
        "ffmpeg", "-nostdin", "-v", "error", "-filter_threads", "1",
        "-f", "lavfi", "-i", f"color=black:s={WIDTH}x{HEIGHT}:r=30",
        "-vf", f"settb=1/1000,setpts={timestamp},ass=cues.ass",
        "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-threads", "1", "-",
    ]
    png = subprocess.check_output(ffmpeg, cwd=folder)
    image = np.asarray(Image.open(BytesIO(png)).convert("L"))
    y, x = np.where(image >= 20)
    if not len(y):
        raise ValueError(f"No rendered cue at {timestamp} ms")
    return int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1


def check(disc, subtitles):
    document = json.loads(subtitles.read_text(encoding="utf-8-sig"))
    mask = read_mask(disc, document["movie"])
    if mask is None:
        print(f"{document['movie']} has no movie mask")
        return
    rows = document["segments"]
    count, script, fmt = rendering_script(subtitles, max(row["end_ms"] for row in rows))
    if not document.get("portrait_dialogue") or fmt != "ass" or count != len(rows):
        raise ValueError("Masked scenes need separately positioned portrait cues")
    with TemporaryDirectory(prefix="movie-mask-") as temporary:
        folder = Path(temporary)
        (folder / "cues.ass").write_text(script, encoding="utf-8")
        for row in rows:
            timestamp = (row["start_ms"] + row["end_ms"]) // 2
            left, top, right, bottom = caption_bounds(folder, timestamp)
            # Include the three-pixel Portrait outline around the light glyphs.
            region = mask[max(0, top - 3):bottom + 3, max(0, left - 3):right + 3]
            if (region < 245).any():
                raise ValueError(f"{row['source']} extends outside the opaque panel")
            print(f"{row['source']} {(left, top, right - left, bottom - top)}")
    print(f"{document['movie']}: {count} cues fit the mask")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("subtitles", type=Path)
    args = parser.parse_args()
    try:
        check(args.disc, args.subtitles)
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
