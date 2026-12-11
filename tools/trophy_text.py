"""Export the original Japanese and shipped English trophy descriptions."""

import argparse
import json
from pathlib import Path
import struct
from xml.etree import ElementTree


def parse(path):
    data = path.read_bytes()
    magic, version, size, count, record_size = struct.unpack_from(">IIQII", data)
    if (magic, version, size, record_size) != (0xDCA24D00, 1, len(data), 64):
        raise ValueError("Unsupported TRP header")
    documents = {}
    for i in range(count):
        name, offset, length = struct.unpack_from(">32sQQ", data, 64 + i * record_size)
        name = name.split(b"\0", 1)[0]
        if name in (b"TROP.SFM", b"TROP_00.SFM"):
            if offset + length > len(data):
                raise ValueError(f"Truncated trophy document {name!r}")
            documents[name] = ElementTree.fromstring(data[offset:offset + length])

    japanese = documents[b"TROP_00.SFM"]
    english = documents[b"TROP.SFM"]
    rows = []
    for tag in ("title-name", "title-detail"):
        rows.append({"id": tag, "jp": japanese.findtext(tag), "en_shipped": english.findtext(tag)})
    by_id = {element.attrib["id"]: element for element in english.findall("trophy")}
    for trophy in japanese.findall("trophy"):
        code = trophy.attrib["id"]
        if by_id[code].attrib != trophy.attrib:
            raise ValueError(f"Locale trophy attributes differ for {code}")
        for field in ("name", "detail"):
            rows.append({"id": f"{code}:{field}", "jp": trophy.findtext(field),
                         "en_shipped": by_id[code].findtext(field)})
    if any(not (row["jp"] and row["en_shipped"]) for row in rows):
        raise ValueError("A trophy text field is empty")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        rows = parse(args.package)
        print(f"{(len(rows)-2)//2} trophies and {len(rows)} Japanese/English text pairs")
        print(ascii(rows[2]))
        if args.output and args.write:
            with args.output.open("x", encoding="utf-8", newline="\n") as output:
                json.dump(rows, output, ensure_ascii=False, indent=2)
                output.write("\n")
    except (ValueError, OSError, struct.error, ElementTree.ParseError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
