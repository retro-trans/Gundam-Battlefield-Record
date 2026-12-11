"""Burn English cues into a local MPEG-2 PAMF movie and verify the remux."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import wave

from movie_audio import FILE_STREAM, is_wave, pcm_metadata


PTS = re.compile(r"^\s*(start_pts|end_pts)\s*:\s*(0x[\da-fA-F]+)", re.M)
TIMECODE = re.compile(r"(\d\d):([0-5]\d):([0-5]\d),(\d{3})")
STYLE = "subtitles=cues.srt:force_style='FontName=Arial,FontSize=18,Outline=1.8,MarginV=18'"
ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Speech,Arial,45,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,4.5,0,2,60,60,45,1
Style: Card,Arial,37,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,2,60,60,45,1
Style: Portrait,Arial,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,3,0,2,24,24,28,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def timings(report):
    pairs = PTS.findall(report)
    if len(pairs) < 2 or [name for name, _value in pairs[:2]] != ["start_pts", "end_pts"]:
        raise ValueError("PAMF report does not contain the sequence timing")
    return tuple(int(value, 16) for _name, value in pairs[:2])


def milliseconds(code):
    match = TIMECODE.fullmatch(code)
    if not match:
        raise ValueError(f"Invalid subtitle time {code!r}")
    hours, minutes, seconds, ms = map(int, match.groups())
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + ms


def timecode(value):
    seconds, ms = divmod(value, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def cue_content(path):
    content = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() != ".json":
        return content
    draft = json.loads(content)
    if draft["schema"] != 1:
        raise ValueError("Unsupported movie subtitle JSON schema")
    blocks = []
    for index, cue in enumerate(draft["segments"], 1):
        en = cue.get("en", "").strip()
        if not en or "\0" in en:
            raise ValueError(f"Missing subtitle text at cue {index}")
        start, end = timecode(cue["start_ms"]), timecode(cue["end_ms"])
        blocks.append(f"{index}\n{start} --> {end}\n{en}")
    return "\n\n".join(blocks)


def checked_cues(path, duration):
    content = cue_content(path).strip()
    cues = re.split(r"\n\s*\n", content)
    previous = 0
    for index, cue in enumerate(cues, 1):
        lines = cue.splitlines()
        if len(lines) < 3 or lines[0] != str(index):
            raise ValueError(f"Missing subtitle number, timing, or text at cue {index}")
        times = lines[1].split(" --> ")
        if len(times) != 2:
            raise ValueError(f"Invalid timing at cue {index}")
        start, end = map(milliseconds, times)
        if not previous <= start < end <= duration:
            raise ValueError(f"Cue {index} overlaps another cue or runs outside the movie")
        previous = end
    return len(cues), content + "\n"


def rendering_script(path, duration):
    count, cues = checked_cues(path, duration)
    if path.suffix.lower() != ".json":
        return count, cues, "srt"
    movie = json.loads(path.read_text(encoding="utf-8-sig"))
    cards = movie.get("cards", [])
    speech = movie["segments"]
    portrait = movie.get("portrait_dialogue", False)
    if not cards and not portrait and not any("position" in cue for cue in speech):
        return count, cues, "srt"
    if portrait and any("position" not in cue for cue in speech):
        raise ValueError("Portrait dialogue needs a position for every cue")

    def ass_time(value):
        return timecode(value).replace(",", ".")[:-1]

    events = []
    last_card_end = {}
    for style, rows in (("Portrait" if portrait else "Speech", speech), ("Card", cards)):
        for index, cue in enumerate(rows, 1):
            x, y = cue.get("position", (640, 675))
            start, end = cue["start_ms"], cue["end_ms"]
            en = cue["en"].strip()
            if type(x) is not int or type(y) is not int or not (0 < x < 1280 and 0 < y < 720):
                raise ValueError(f"Invalid {style.lower()} position at cue {index}")
            valid_time = 0 <= start < end <= duration and start // 10 < end // 10
            if not en or any(ch in en for ch in "{}\\\0") or not valid_time:
                raise ValueError(f"Invalid positioned {style.lower()} cue {index}")
            if style == "Card":
                if start < last_card_end.get((x, y), 0):
                    raise ValueError(f"Overlapping cards at position {(x, y)}")
                last_card_end[x, y] = end
            tag = r"{\pos(" + f"{x},{y}" + ")}"
            line = en.replace("\n", r"\N")
            events.append((start, f"Dialogue: 0,{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{tag}{line}\n"))
    return count + len(cards), ASS_HEADER + "".join(line for _, line in sorted(events)), "ass"


def video_metadata(video):
    command = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json", str(video)]
    return json.loads(subprocess.check_output(command))["streams"][0]


def prepare_audio(source, destination, metadata):
    if source.suffix != ".lpcm":
        shutil.copyfile(source, destination / source.name)
        return
    index = int(FILE_STREAM.search(source.name)[1])
    pcm = metadata[index]
    if (pcm["channels"], pcm["sample_rate"], pcm["bits_per_sample"]) != (2, 48000, 16):
        raise ValueError("Expected the game's 48 kHz stereo 16-bit LPCM")
    wav = destination / source.with_suffix(".wav").name
    if is_wave(source):
        shutil.copyfile(source, wav)
        return
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "s16be", "-ar", "48000", "-ac", "2",
                    "-i", str(source), "-c:a", "pcm_s16le", str(wav)], check=True)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.digest()


def audio_matches(original, rebuilt):
    if sha256(original) == sha256(rebuilt):
        return True
    if original.suffix != ".lpcm" or not is_wave(original) or not is_wave(rebuilt):
        return False
    with wave.open(str(original), "rb") as source, wave.open(str(rebuilt), "rb") as result:
        if source.getparams() != result.getparams():
            return False
        while chunk := source.readframes(48000):
            if result.readframes(48000) != chunk:
                return False
    return True


def build(pamftool, report, cues, video, audio, output, subtitle_format="srt"):
    source_time = timings(report)
    meta = video_metadata(video)
    if (meta["codec_name"], meta["profile"], meta["field_order"], meta["pix_fmt"]) != (
            "mpeg2video", "Main", "progressive", "yuv420p"):
        raise ValueError("Expected a progressive MPEG-2 Main Profile movie")
    frame_rate = Fraction(meta["r_frame_rate"]) if meta["r_frame_rate"] != "0/0" else 0
    level = {4: "high", 6: "high1440", 8: "main"}.get(meta["level"])
    bitrate = int(meta["bit_rate"])
    if not frame_rate or not level or bitrate <= 0:
        raise ValueError("Source movie uses an unsupported frame rate, bitrate, or MPEG-2 level")
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="subtitle-", dir=output.parent) as temporary:
        work = Path(temporary).resolve()
        with (work / f"cues.{subtitle_format}").open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(cues)
        streams = work / "streams"
        streams.mkdir()
        color = []
        for field, flag in (("color_primaries", "-color_primaries"), ("color_transfer", "-color_trc"),
                            ("color_space", "-colorspace")):
            if field in meta:
                color.extend((flag, meta[field]))
        filter_spec = "ass=cues.ass" if subtitle_format == "ass" else STYLE
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(video), "-vf", filter_spec, "-an",
                        "-c:v", "mpeg2video", "-profile:v", "main", "-level:v", level, "-pix_fmt", "yuv420p",
                        "-b:v", str(bitrate), "-maxrate", str(bitrate), "-bufsize", "7340032", "-g", "12", "-bf", "2",
                        *color, "-f", "mpeg2video", str(streams / video.name)], cwd=work, check=True)
        media = video_metadata(streams / video.name)
        for field in ("codec_name", "profile", "level", "width", "height", "r_frame_rate", "pix_fmt"):
            if media[field] != meta[field]:
                raise ValueError(f"The encoder changed {field}")
        metadata = pcm_metadata(report)
        for track in audio:
            prepare_audio(track, streams, metadata)
        movie = work / output.name
        subprocess.run(["dotnet", str(pamftool), "-mux", str(streams), str(movie)], check=True,
                       stdout=subprocess.PIPE)
        recheck = work / "recheck"
        rebuilt = subprocess.check_output(["dotnet", str(pamftool), "-demux", str(movie), str(recheck)])
        start, end = timings(rebuilt.decode("utf-8", "replace"))
        expected_start, expected_end = source_time
        if abs(start - expected_start) > 1 or abs((end - start) - (expected_end - expected_start)) > 90000 / frame_rate:
            raise ValueError("PAMF timing differs from the source")
        for track in audio:
            if not audio_matches(track, recheck / track.name):
                raise ValueError(f"Remux changed the audio at {track.name}")
        movie.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decoded", type=Path, help="one movie directory made by movie_audio.py")
    parser.add_argument("subtitles", type=Path, help="an SRT or timed English subtitle JSON file")
    parser.add_argument("output", type=Path)
    parser.add_argument("--pamftool", type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        root = args.decoded.resolve()
        video, = (root / "streams").glob("*.m2v")
        audio = sorted(path for path in (root / "streams").iterdir() if path.suffix in (".ac3", ".lpcm", ".at3"))
        if not audio or not args.pamftool.is_file():
            raise ValueError("Missing demuxed audio or PAMFtool")
        if args.output.name != video.name.split(".s00_", 1)[0] + ".pam":
            raise ValueError("Use the original movie filename inside a separate output directory")
        report = (root / "pamf.txt").read_text(encoding="utf-8")
        start, end = timings(report)
        count, cues, subtitle_format = rendering_script(args.subtitles, (end - start) // 90)
        print(f"{count} subtitle cues, {len(audio)} source audio tracks, {(end - start) / 90000:.3f}s", flush=True)
        if args.write:
            build(args.pamftool.resolve(), report, cues, video, audio, args.output.resolve(), subtitle_format)
            print(f"Verified PAMF written to {args.output}")
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
