"""Estimate 720p mission-caption widths from the measured radio HUD."""

import argparse
import json
from pathlib import Path

from build_xmb import combined_translations, controls
from font_metrics import Font


def caption_references(catalog, shared_radio=False):
    references = {}
    for filename, table in catalog.items():
        prefixes = ("M", "ur", "zr") if shared_radio and filename == "caption0000.cap" else ("M",)
        mission_cues = {
            index for group in table["groups"] if group["group"].startswith(prefixes)
            for index in group["cues"]
        }
        for cue in table["cues"]:
            if cue["index"] in mission_cues:
                for identifier in cue["text_ids"]:
                    references.setdefault(identifier, f"{filename}/{cue['label']}")
    return references


def inspect(translations, references, font, gap, scale):
    measured = []
    unresolved = []
    for asset, rows in translations.items():
        for node, line in rows.items():
            identifier = f"{asset}:{node}"
            if identifier not in references:
                continue
            tokens, control_chars = controls(line)
            if tokens or set(control_chars) - {"\n"} or not line.isascii():
                unresolved.append((identifier, references[identifier]))
                continue
            width = max(font.bounds_width(part, gap=gap) for part in line.split("\n"))
            measured.append((width * scale, identifier, references[identifier]))
    return measured, unresolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("translation", nargs="+", type=Path, help="reviewed XMB translation files")
    parser.add_argument("--captions", type=Path, default=Path("work/source/caption-text.json"))
    parser.add_argument("--font", type=Path,
                        default=Path("work/source/text-assets/game/language/font_g24.bin"))
    parser.add_argument("--measurement", type=Path, default=Path("work/ui/0.1.12-radio-fit.json"))
    parser.add_argument("--shared-radio", action="store_true",
                        help="also estimate shared character captions using the measured mission HUD width")
    args = parser.parse_args()
    try:
        references = caption_references(json.loads(args.captions.read_text(encoding="utf-8")), args.shared_radio)
        measurement = json.loads(args.measurement.read_text(encoding="utf-8"))
        screen = measurement["resolution"]
        boundary = measurement["elements"][0]["ammo_hud_left_edge"]
        profile = measurement["measurement"]
        if (screen["width"], screen["height"]) != (1280, 720) or args.font.name != profile["font"]:
            raise ValueError("Expected the measured 720p radio HUD and matching HD font")
        limit = 2 * boundary - screen["width"]
        if not 0 < limit <= screen["width"]:
            raise ValueError("Invalid measured radio HUD boundary")
        font = Font(args.font.read_bytes())
        measured, unresolved = inspect(combined_translations(args.translation), references, font,
                                       profile["gap_atlas_units"], profile["approximate_pixels_per_atlas_unit"])
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    overflow = sorted((row for row in measured if row[0] > limit), reverse=True)
    scope = "mission and shared radio" if args.shared_radio else "mission"
    print(f"{len(measured)} {scope} rows estimated against a {limit} px radio width at 720p.")
    for width, identifier, cue in overflow:
        print(f"{width:.0f} px  {cue}  {identifier}")
    for identifier, cue in unresolved:
        print(f"Unmeasured glyphs or controls  {cue}  {identifier}")
    print(f"{len(overflow)} estimated overlaps, {len(unresolved)} rows need manual measurement.")


if __name__ == "__main__":
    main()
