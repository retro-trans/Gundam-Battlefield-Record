"""Stage timed Japanese speech drafts from locally decoded movie audio."""

import argparse
import json
from pathlib import Path
import subprocess


def movie_tracks(source, codec):
    manifests = [source] if source.is_file() else sorted(source.rglob("tracks.json"))
    root = source.parent if source.is_file() else source
    for manifest in manifests:
        for track in json.loads(manifest.read_text(encoding="utf-8")):
            if codec and Path(track.get("source", "")).suffix != "." + codec:
                continue
            name = Path(track["wav"])
            if name.name != str(name) or name.suffix != ".wav":
                raise ValueError(f"Invalid audio filename in {manifest}")
            wav = manifest.parent / name
            if not wav.is_file():
                raise ValueError(f"Missing audio for {manifest.parent.relative_to(root)}")
            yield wav, wav.relative_to(root).with_suffix("")


def transcribe(args, wav, prefix):
    prefix.parent.mkdir(parents=True, exist_ok=True)
    args_list = [str(args.whisper.resolve()), "-m", str(args.model), "-f", str(wav), "-l", "ja",
                 "-t", str(args.threads), "-osrt", "-ojf", "-of", str(prefix), "--vad", "-vm", str(args.vad),
                 "-vp", "150"]
    with prefix.with_suffix(".log").open("wb") as log:
        subprocess.run(args_list, stdout=log, stderr=subprocess.STDOUT, check=True)
    output = prefix.with_suffix(".json")
    if not output.is_file():
        log_text = prefix.with_suffix(".log").read_text(encoding="utf-8", errors="replace")
        if "no speech segments found" not in log_text.lower():
            raise ValueError(f"No transcript saved for {wav.name}")
        output.write_text('{"transcription": [], "vad_no_speech": true}\n', encoding="utf-8")
    data = json.loads(output.read_text(encoding="utf-8"))
    return len(data["transcription"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="audio directory or one tracks.json manifest")
    parser.add_argument("output", type=Path)
    parser.add_argument("--whisper", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--vad", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--codec", choices=("lpcm", "ac3", "at3"), help="limit the pass to one original audio codec")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.threads < 1 or not all(path.is_file() for path in (args.whisper, args.model, args.vad)):
        parser.error("Supply an existing Whisper executable, models, and a positive thread count")
    try:
        tracks = list(movie_tracks(args.source, args.codec))
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if not tracks:
        parser.error("No decoded audio tracks found")
    print(f"{len(tracks)} tracks for local Japanese transcription", flush=True)
    if not args.write:
        for _wav, relative in tracks[:10]:
            print(relative)
        return
    failed = 0
    for wav, relative in tracks:
        prefix = args.output / relative
        try:
            if prefix.with_suffix(".json").exists():
                data = json.loads(prefix.with_suffix(".json").read_text(encoding="utf-8"))
                count = len(data["transcription"])
            else:
                count = transcribe(args, wav, prefix)
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            print(f"{relative}: failed ({error})", flush=True)
            failed += 1
        else:
            print(f"{relative}: {count} draft segments", flush=True)
    if failed:
        parser.exit(1, f"{failed} track(s) need another pass\n")


if __name__ == "__main__":
    main()
