"""Draft XMB translations locally for accuracy, editorial, and proofreading review."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import urllib.request
from urllib.error import HTTPError

from build_xmb import PLACEHOLDER, combined_translations, controls
from text_xmb import JAPANESE


PROTECTED = re.compile(r"[\r\n\t]|" + PLACEHOLDER.pattern)
MARKER = re.compile(r"\[KEEP(\d+)\]")
PUNCTUATION = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-"})


def ordered_rows(files, captions):
    by_id = {row["id"]: row for path, rows in files.items()
             if Path(path).name.startswith("lang_file_jp") for row in rows}
    ordered = {}
    for asset, content in captions.items():
        for group in content["groups"]:
            for index in group["cues"]:
                cue = content["cues"][index]
                if cue["text_match"] != "unique":
                    continue
                key = cue["text_ids"][0]
                ordered.setdefault(key, (f"{asset}/{group['group']}", by_id[key]))
    for key, row in by_id.items():
        ordered.setdefault(key, (key.rsplit(":", 1)[0], row))
    return list(ordered.values())


def protect(source):
    tokens = []

    def replace(match):
        tokens.append(match[0])
        return f"[KEEP{len(tokens) - 1}]"

    return PROTECTED.sub(replace, source), tokens


def decode_draft(raw, source, tokens):
    if not isinstance(raw, str) or not raw.strip() or JAPANESE.search(raw) or "\0" in raw:
        raise ValueError("Expected nonempty English text")
    if [int(i) for i in MARKER.findall(raw)] != list(range(len(tokens))):
        raise ValueError("Control marker mismatch")
    result = MARKER.sub(lambda match: tokens[int(match[1])], raw.strip().translate(PUNCTUATION))
    if controls(source) != controls(result):
        raise ValueError("Control code mismatch")
    return result


def response_schema():
    row = {"type": "object", "properties": {"id": {"type": "integer"}, "en": {"type": "string"}},
           "required": ["id", "en"], "additionalProperties": False}
    return {"type": "object", "properties": {"rows": {"type": "array", "items": row}},
            "required": ["rows"], "additionalProperties": False}


def split_for_draft(source):
    pieces = []
    start = 0
    for control in PROTECTED.finditer(source):
        pieces.append(source[start:control.start()])
        pieces.append(control[0])
        start = control.end()
    pieces.append(source[start:])
    targets = [i for i in range(0, len(pieces), 2) if pieces[i].strip() and JAPANESE.search(pieces[i])]
    for i in range(0, len(pieces), 2):
        if not pieces[i].strip():
            pieces[i] = pieces[i].replace("\u3000", " ")
    return pieces, targets


def assemble_draft(answer, source, pieces, targets):
    if not isinstance(answer, list) or len(answer) != len(targets):
        raise ValueError("Expected one translation per text fragment")
    for index, text in zip(targets, answer):
        draft_text = decode_draft(text, pieces[index], [])
        left = re.match(r"[ \u3000]*", pieces[index])[0]
        right = re.search(r"[ \u3000]*$", pieces[index])[0]
        pieces[index] = " " * len(left) + draft_text + " " * len(right)
    result = "".join(pieces)
    if not result.strip() or JAPANESE.search(result) or "\0" in result or controls(source) != controls(result):
        raise ValueError("Invalid English text or control code mismatch")
    return result


def draft(port, batch, glossary, fixed_controls=False):
    rows, tokens = [], []
    for i, (scene, ref) in enumerate(batch):
        if fixed_controls:
            pieces, targets = split_for_draft(ref["jp"])
            start = len(rows)
            for offset, target in enumerate(targets):
                fragment = {"id": start + offset, "scene": scene, "text": pieces[target]}
                if len(targets) > 1:
                    fragment["context"] = "".join(pieces)
                rows.append(fragment)
            tokens.append((start, len(rows), pieces, targets))
        else:
            protected, retained = protect(ref["jp"])
            rows.append({"id": i, "scene": scene, "text": protected})
            tokens.append(retained)
    script = "\n".join(ref["jp"] for _scene, ref in batch)
    terms = {item["jp"]: item["en"] for item in glossary if item["jp"] in script}
    format_hint = (
        "Translate only the text field of each input item. Its context field shows the whole line for context. "
        "Keep each fragment cut at the same point. Do not add line breaks, tags, or format symbols. "
        if fixed_controls else
        "Copy each [KEEPn] marker verbatim into its own row, in the same order, including end-of-line markers. "
        "These markers take the place of control codes or line breaks. Add no new markers or line breaks. "
    )
    system = (
        "Draft natural English for a Japanese Gundam strategy/action game. Use scene context and the glossary. "
        "Translate one input row to one output row with its existing ID. Keep cuts and interruptions. "
        + format_hint + "Use only the provided evidence for who speaks or acts. Preserve "
        "the force of the original, restore implied subjects where context supports them, and prefer spoken English "
        "in dialogue. A lone fullwidth hyphen is a display dash. Output English text only in each en field."
    )
    body = {"model": "local", "temperature": 0.2, "max_tokens": 2048,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": json.dumps({"glossary": terms, "rows": rows}, ensure_ascii=False)}],
            "response_format": {"type": "json_schema", "json_schema": {"name": "draft", "schema": response_schema()}}}
    answer = []
    if rows:
        request = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                         data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=180) as response:
            payload = json.load(response)
        answer = json.loads(payload["choices"][0]["message"]["content"])["rows"]
    if [entry["id"] for entry in answer] != list(range(len(rows))):
        raise ValueError("Model response has missing or reordered row IDs")
    for index, ((scene, ref), retained) in enumerate(zip(batch, tokens)):
        try:
            if fixed_controls:
                start, end, pieces, targets = retained
                en = assemble_draft([row["en"] for row in answer[start:end]], ref["jp"], pieces, targets)
            else:
                en = decode_draft(answer[index]["en"], ref["jp"], retained)
        except ValueError as error:
            yield {"id": ref["id"], "scene": scene, "error": str(error)}
        else:
            yield {"id": ref["id"], "scene": scene, "en": en, "status": "unreviewed",
                   "source_sha256": sha256(ref["jp"].encode("utf-8")).hexdigest()}


def draft_with_retry(port, batch, glossary, fixed_controls):
    try:
        return list(draft(port, batch, glossary, fixed_controls))
    except HTTPError as error:
        if error.code != 400:
            raise
        reason = "Local model rejected the request"
    except ValueError as error:
        reason = str(error)
    if len(batch) == 1:
        scene, row = batch[0]
        return [{"id": row["id"], "scene": scene, "error": reason}]
    split = len(batch) // 2
    return (draft_with_retry(port, batch[:split], glossary, fixed_controls) +
            draft_with_retry(port, batch[split:], glossary, fixed_controls))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("work/source/xmb.json"))
    parser.add_argument("--captions", type=Path, default=Path("work/source/caption-text.json"))
    parser.add_argument("--glossary", type=Path, default=Path("work/glossary/gundam-0081.json"))
    parser.add_argument("--approved", type=Path, action="append", help="reviewed translation file, repeat as needed")
    parser.add_argument("--output", type=Path, default=Path("work/source/local-draft.jsonl"))
    parser.add_argument("--port", type=int, default=24882)
    parser.add_argument("--batch", type=int, default=20)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--fixed-controls", action="store_true", help="keep line breaks and format tokens outside inference")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.batch <= 80:
        parser.error("Batch size must be between 1 and 80")
    source = json.loads(args.catalog.read_text(encoding="utf-8"))["files"]
    captions = json.loads(args.captions.read_text(encoding="utf-8"))
    glossary = json.loads(args.glossary.read_text(encoding="utf-8"))
    paths = args.approved or [Path("work/translation/en/starter.en.json")]
    approved = {f"{path}:{node}" for path, rows in combined_translations(paths).items() for node in rows}
    drafted = {}
    if args.output.is_file():
        with args.output.open(encoding="utf-8") as previous:
            for line in previous:
                entry = json.loads(line)
                if "en" in entry:
                    drafted[entry["id"]] = entry["source_sha256"]
    waiting = [(scene, row) for scene, row in ordered_rows(source, captions)
               if row["id"] not in approved and drafted.get(row["id"]) != sha256(row["jp"].encode("utf-8")).hexdigest()]
    waiting = waiting[:args.limit]
    print(f"{len(waiting)} XMB rows queued for an offline draft, {len(approved)} existing translations, "
          f"{len(drafted)} prior drafts", flush=True)
    for scene, row in waiting[:5]:
        print(row["id"], scene, flush=True)
    if not args.write:
        return
    args.output.parent.mkdir(parents=True, exist_ok=True)
    glossary_terms = glossary["characters"] + glossary["terms"]
    with args.output.open("a", encoding="utf-8", newline="\n") as output:
        for start in range(0, len(waiting), args.batch):
            batch = waiting[start:start + args.batch]
            result = draft_with_retry(args.port, batch, glossary_terms, args.fixed_controls)
            for record in result:
                output.write(json.dumps(record, ensure_ascii=True) + "\n")
            output.flush()
            print(f"{start + len(batch)}/{len(waiting)} attempted, {sum('en' in row for row in result)}/{len(batch)} accepted in last batch", flush=True)


if __name__ == "__main__":
    main()
