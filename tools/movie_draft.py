"""Draft timed English from local Japanese movie transcripts for subtitle review."""

import argparse
import json
from pathlib import Path

from local_draft import draft_with_retry
from text_xmb import JAPANESE


def draft_track(transcript, scene, port, glossary):
    timeline = []
    source = []
    for index, segment in enumerate(transcript["transcription"], 1):
        text = segment["text"].strip()
        start, end = segment["offsets"]["from"], segment["offsets"]["to"]
        if not 0 <= start <= end:
            raise ValueError(f"Invalid time for segment {index}")
        row = {"id": index, "start_ms": start, "end_ms": end, "status": "review_timing" if start == end else "unreviewed"}
        timeline.append(row)
        if JAPANESE.search(text):
            source.append((scene, {"id": index, "jp": text}))
        elif text:
            row["en"] = text

    for offset in range(0, len(source), 12):
        drafts = draft_with_retry(port, source[offset:offset + 12], glossary, fixed_controls=True)
        for draft in drafts:
            row = timeline[draft["id"] - 1]
            if "en" in draft:
                row["en"] = draft["en"]
                row["source_sha256"] = draft["source_sha256"]
            else:
                row["status"] = "needs_translation"
                row["error"] = draft["error"]

    return {"schema": 1, "status": "unreviewed", "segments": timeline}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory with locally generated Whisper JSON files")
    parser.add_argument("output", type=Path)
    parser.add_argument("--glossary", type=Path, default=Path("work/glossary/gundam-0081.json"))
    parser.add_argument("--port", type=int, default=24882)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    paths = sorted(args.source.rglob("audio-*.json"))
    if not paths:
        parser.error("No source movie transcript JSON files")
    counts = []
    glossary = json.loads(args.glossary.read_text(encoding="utf-8"))
    terms = glossary["characters"] + glossary["terms"]
    for path in paths:
        relative = path.relative_to(args.source)
        transcript = json.loads(path.read_text(encoding="utf-8"))
        count = len(transcript["transcription"])
        counts.append(count)
        output = args.output / relative
        if not args.write or output.exists():
            continue
        try:
            draft = draft_track(transcript, relative.as_posix(), args.port, terms)
        except (OSError, ValueError, KeyError) as error:
            parser.exit(1, f"{relative}: {error}\n")
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(draft, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        print(f"{relative}: {sum('en' in row for row in draft['segments'])}/{count} draft subtitles", flush=True)
    print(f"{len(paths)} tracks, {sum(counts)} source segments", flush=True)


if __name__ == "__main__":
    main()
