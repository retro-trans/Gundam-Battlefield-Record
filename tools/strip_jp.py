"""Write an English-only translation file from a local working file."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from text_xmb import JAPANESE


def read_translations(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["schema"] != 1:
        raise ValueError(f"Unsupported translation schema in {path.name}")
    files = {}
    for asset, rows in data["files"].items():
        english = {}
        for node, entry in rows.items():
            text = entry if isinstance(entry, str) else entry.get("en")
            if text is None or text == "":
                continue
            if not node.isdecimal() or not isinstance(text, str) or JAPANESE.search(text) or "\0" in text:
                raise ValueError(f"Invalid English text or node at {asset}:{node}")
            english[node] = text
        if english:
            files[asset] = english
    return {"schema": 1, "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("working", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = read_translations(args.working)
    destination = args.working.with_suffix(".en.json")
    print(f"{sum(map(len, data['files'].values()))} English rows -> {destination}")
    for asset, rows in data["files"].items():
        print(asset, next(iter(rows.items())))
    if args.write:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=destination.parent,
                                suffix=".tmp", delete=False) as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.write("\n")
        Path(out.name).replace(destination)


if __name__ == "__main__":
    main()
