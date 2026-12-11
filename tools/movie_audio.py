"""Decode Battlefield Record movie tracks for local Japanese transcription."""

import argparse
import json
from pathlib import Path
import re
import subprocess


STREAM = re.compile(r"Stream #(\d+) -- ([^(]+)")
FIELD = re.compile(r"\s*(channels|sample_rate|bits_per_sample)\s*:\s*(\d+)")
FILE_STREAM = re.compile(r"\.s(\d+)_")


def is_wave(path):
    with path.open("rb") as stream:
        header = stream.read(12)
    return header[:4] in (b"RIFF", b"RF64") and header[8:] == b"WAVE"


def pcm_metadata(report):
    streams = {}
    current = None
    for line in report.splitlines():
        stream = STREAM.search(line)
        if stream:
            current = int(stream[1]) if stream[2].strip() == "LPCM" else None
            if current is not None:
                streams[current] = {}
        field = FIELD.match(line)
        if field and current is not None:
            streams[current][field[1]] = int(field[2])
    return streams


def decode_movie(pamftool, movie, output):
    output.mkdir(parents=True, exist_ok=False)
    streams = output / "streams"
    report = subprocess.run(["dotnet", str(pamftool), "-demux", str(movie), str(streams)],
                            check=True, stdout=subprocess.PIPE).stdout.decode("utf-8", "replace")
    (output / "pamf.txt").write_text(report, encoding="utf-8")
    metadata = pcm_metadata(report)
    tracks = []
    for stream in sorted(streams.iterdir()):
        if stream.suffix not in (".lpcm", ".at3", ".ac3"):
            continue
        index = int(FILE_STREAM.search(stream.name)[1])
        parameters = []
        if stream.suffix == ".lpcm" and not is_wave(stream):
            fmt = metadata[index]
            if fmt["bits_per_sample"] not in (16, 24):
                raise ValueError(f"Unsupported PCM depth in {stream.name}")
            parameters = ["-f", f"s{fmt['bits_per_sample']}be", "-ar", str(fmt["sample_rate"]),
                          "-ac", str(fmt["channels"])]
        destination = output / f"audio-{index:02d}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", *parameters, "-i", str(stream),
                        "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(destination)], check=True)
        tracks.append({"stream": index, "source": stream.name, "wav": destination.name})
    (output / "tracks.json").write_text(json.dumps(tracks, indent=2) + "\n", encoding="utf-8")
    return tracks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pamftool", type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if not args.pamftool.is_file():
        parser.error("Pass the public PAMFtool build's .NET DLL")
    movies = sorted(args.source.rglob("*.pam")) if args.source.is_dir() else [args.source]
    if not movies or not all(movie.is_file() for movie in movies):
        parser.error("No PAMF files found")
    print(f"{len(movies)} PAMF files", flush=True)
    if not args.write:
        for movie in movies[:10]:
            print(movie)
        return
    failures = 0
    for movie in movies:
        relative = movie.relative_to(args.source) if args.source.is_dir() else Path(movie.name)
        output = args.output / relative.parent / relative.stem
        try:
            tracks = decode_movie(args.pamftool, movie, output)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            print(f"{relative}: {error}", flush=True)
            failures += 1
        else:
            print(f"{relative}: {len(tracks)} tracks", flush=True)
    if failures:
        parser.exit(1, f"{failures} movie(s) need another pass\n")


if __name__ == "__main__":
    main()
