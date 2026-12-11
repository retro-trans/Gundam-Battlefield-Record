"""Export consecutive caption cues with source text, drafts, and nearby cues for review."""

import argparse
import json
from pathlib import Path

from build_xmb import combined_translations


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def cue_rows(captions, source, draft, reviewed):
    for asset, table in captions.items():
        groups = {}
        for group in table["groups"]:
            for index in group["cues"]:
                groups.setdefault(index, []).append(group["group"])
        for cue in table["cues"]:
            readings = list(cue.get("uncataloged_readings", []))
            for text_id in cue["text_ids"]:
                table_path, node = text_id.rsplit(":", 1)
                approved = reviewed.get(table_path, {}).get(node)
                english = approved if approved is not None else draft.get(table_path, {}).get(node)
                readings.append({"id": text_id, "jp": source[text_id], "en": english,
                                 "reviewed": approved is not None})
            yield {"caption": asset, "cue": cue["index"], "label": cue["label"], "timing_value": cue["timing_value"],
                   "groups": groups.get(cue["index"], []), "text_match": cue["text_match"], "readings": readings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("caption", help="caption file at the start of the review slice")
    parser.add_argument("label", help="first cue label in the slice")
    parser.add_argument("--catalog", type=Path, default=Path("work/source/xmb.json"))
    parser.add_argument("--captions", type=Path, default=Path("work/source/caption-text.json"))
    parser.add_argument("--draft", type=Path, default=Path("work/source/xmb-en-review-draft.json"))
    parser.add_argument("--reviewed", type=Path, nargs="+", default=[], help="prefer these reviewed XMB translation files")
    parser.add_argument("--output", type=Path, help="write the local review JSON with source text")
    args = parser.parse_args()
    try:
        source = {row["id"]: row["jp"] for rows in read_json(args.catalog)["files"].values() for row in rows}
        rows = list(cue_rows(read_json(args.captions), source, read_json(args.draft)["files"],
                             combined_translations(args.reviewed)))
        starts = [index for index, cue in enumerate(rows)
                  if (cue["caption"], cue["label"]) == (args.caption, args.label)]
        if len(starts) != 1:
            raise ValueError("Provide a caption filename and cue label that identify exactly one cue")
        first = starts[0]
        end = min(first + 80, len(rows))
        result = {"before": rows[max(0, first - 2):first], "slice": rows[first:end], "after": rows[end:end + 2]}
        print(f"{len(result['slice'])} cues from {rows[first]['caption']}/{rows[first]['label']} through "
              f"{rows[end - 1]['caption']}/{rows[end - 1]['label']}")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as output:
                json.dump(result, output, indent=2, ensure_ascii=False)
                output.write("\n")
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
