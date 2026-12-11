"""Match extracted Lua strings to their local unluac output for usage review."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from text_lua import decode_text


LITERAL = re.compile(r'"((?:\\.|[^"\\])*)"')
ESCAPE = re.compile(rb"\\(?:([0-9]{1,3})|(.))")
ESCAPE_BYTE = {b"a": b"\a", b"b": b"\b", b"f": b"\f", b"n": b"\n", b"r": b"\r", b"t": b"\t", b"v": b"\v"}
REGISTER = r"L\d+_\d+"
ASSIGN_LOCAL = re.compile(rf"^({REGISTER})\s*=\s*(.+)$")
DEBUG_PRINT = re.compile(rf"^( *)({REGISTER})\s*=\s*\2\.Print\s*$")


def literal_bytes(literal):
    def unescape(match):
        digits, raw = match.groups()
        return bytes((int(digits),)) if digits else ESCAPE_BYTE.get(raw, raw)

    return ESCAPE.sub(unescape, literal.encode("latin-1"))


def direct_debug_arguments(lines):
    arguments = set()
    for index in range(1, len(lines)):
        sink = DEBUG_PRINT.fullmatch(lines[index])
        if not sink:
            continue
        indent, function = sink.groups()
        if not re.fullmatch(rf"{indent}{function}\s*=\s*L_db\s*", lines[index - 1]):
            continue

        literals = {}
        call = re.compile(rf"{function}\(([^()]*)\)")
        for cursor in range(index + 1, len(lines)):
            line = lines[cursor][len(indent):].rstrip()
            if not lines[cursor].startswith(indent):
                break
            printed = call.fullmatch(line)
            if printed:
                for name in printed[1].split(","):
                    if name.strip() in literals:
                        arguments.add(literals[name.strip()])
                break
            assignment = ASSIGN_LOCAL.fullmatch(line)
            if not assignment or assignment[1] == function:
                break
            name, value = assignment.groups()
            literals.pop(name, None)
            if LITERAL.fullmatch(value):
                literals[name] = cursor
            else:
                # A value used during another calculation needs separate review.
                for operand in re.findall(rf"\b{REGISTER}\b", LITERAL.sub("", value)):
                    literals.pop(operand, None)
    return arguments


def usage_rows(lines, originals):
    candidates = defaultdict(list)
    wanted = {row["jp"] for row in originals}
    debug_arguments = direct_debug_arguments(lines)
    for index, line in enumerate(lines):
        for match in LITERAL.finditer(line):
            try:
                value, _encoding = decode_text(literal_bytes(match[1]))
            except (UnicodeError, ValueError):
                continue
            if value in wanted:
                candidates[value].append({"line": index + 1, "direct_debug_print": index in debug_arguments,
                                          "context": lines[max(0, index - 3):index + 5]})
    for source in originals:
        matches = candidates[source["jp"]]
        status = "direct_debug_print" if matches and all(row["direct_debug_print"] for row in matches) else (
            "inspect_use" if matches else "unmatched")
        yield {**source, "usage": status, "occurrences": matches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="Lua string catalog from text_lua.py")
    parser.add_argument("decompiled", type=Path, help="directory with local unluac output")
    parser.add_argument("output", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
        results = {}
        for assets in catalog.values():
            for asset, rows in assets.items():
                source = (args.decompiled / asset).read_text(encoding="latin-1").splitlines()
                results[asset] = list(usage_rows(source, rows))
        counts = Counter(row["usage"] for rows in results.values() for row in rows)
        print(f"{len(results)} scripts, {dict(counts)}")
        if args.write:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(results, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
