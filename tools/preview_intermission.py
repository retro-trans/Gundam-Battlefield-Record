"""Prepare an RPCS3-only preview of campaign intermissions, finales, or credits."""

import argparse
import json
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from arb import Archive
from text_lua import FPK_HEADER, FPK_RECORD, fpk_entries
from text_xmb import HEADER, NODE, Xmb
from update_movies import DISC, GAME_ARCHIVE, replace_game_members


MISSIONS = {
    "0100": (9998, 10, 9, (0, 9, 2, -1, -1, -1, -1, -1, -1, -1)),
    "0150": (10000, 20, 10, (0, 3, -1, 2, -1, 9998, 9999, -1, -1, -1)),
}
LATE_TUTORIALS = {
    "eff": (100, "sr001", "sr008"),
    "zeon": (150, "sz001", "sz007"),
}
FINALE_ROUTES = {"eff": (100, 116, 16), "zeon": (150, 166, 17)}
LATE_CLEAR_EVENTS = {
    # Trigger row, last opening event, and the stock clear condition.
    "0116": (10050, 6, (0, 3, -1, 4, -1, 10000, 10010, 10020, 10030, -1)),
    "0117": (9000, 10, (0, 6, 6, 5, -1, 300, -1, -1, -1, -1)),
    "0166": (10000, 10, (0, 5, 5, 13, -1, 1000, 1035, -1, -1, -1)),
    "0167": (10000, 10, (0, 6, 6, 5, -1, 300, -1, -1, -1, -1)),
}
EVENT_ROW = struct.Struct(">18i")
ROW_START = 0x20
EXECUTABLE = Path("PS3_GAME/USRDIR/EBOOT.BIN")
MISSION_CLEAR = (39, 3, -1, -1, -1, -1)


def event_rows(data, mission):
    size, columns, count = struct.unpack_from(">IHH", data, 0x18)
    if (data[:4], data[0x10:0x14], size, columns) != (b"BCsv", b"EVN0", EVENT_ROW.size, 18):
        raise ValueError(f"Unexpected event table layout for mission {mission}")
    if ROW_START + size * count > len(data):
        raise ValueError(f"Truncated event table for mission {mission}")
    rows = {}
    for offset in range(ROW_START, ROW_START + size * count, size):
        row = EVENT_ROW.unpack_from(data, offset)
        if row[0] in rows:
            raise ValueError(f"Duplicate event number {row[0]} in mission {mission}")
        rows[row[0]] = offset, row
    return rows


def opening_clear_events(data, mission):
    rows = event_rows(data, mission)
    trigger, reference, intro_end, original = MISSIONS[mission]
    destination, trigger_row = rows[trigger]
    _, reference_row = rows[reference]
    condition = (0, 3, -1, 1, -1, intro_end, -1, -1, -1, -1)
    if trigger_row[1:11] != original or reference_row[1:11] != condition or trigger_row[11:17] != MISSION_CLEAR:
        raise ValueError(f"Unexpected opening or clear event for mission {mission}")
    output = bytearray(data)
    struct.pack_into(">10i", output, destination + 4, *condition)
    if mission == "0100":
        # The opening script suppresses the clear trigger until after the withdrawal.
        opening_offset, opening_row = rows[reference]
        if opening_row[11:17] != (15, trigger, 650, 660, -1, -1):
            raise ValueError("Unexpected Federation opening event list")
        struct.pack_into(">3i", output, opening_offset + 12 * 4, 650, 660, -1)
    return bytes(output)


def late_clear_events(data, mission):
    rows = event_rows(data, mission)
    trigger, intro_end, original = LATE_CLEAR_EVENTS[mission]
    destination, trigger_row = rows[trigger]
    _, intro_row = rows[intro_end]
    if (trigger_row[1:11] != original or trigger_row[11:17] != MISSION_CLEAR
            or intro_row[11:17] != (1, -1, -1, -1, -1, -1)):
        raise ValueError(f"Unexpected opening or clear event for mission {mission}")
    output = bytearray(data)
    struct.pack_into(">10i", output, destination + 4, 0, 3, -1, 1, -1, intro_end, -1, -1, -1, -1)
    return bytes(output)


def mission_preview(package, mission):
    name = f"m{mission}_event.evt"
    members = {path: bytes(data) for path, data in fpk_entries(package)}
    edit_events = opening_clear_events if mission in MISSIONS else late_clear_events
    expected = edit_events(members[name], mission)
    _, count, records, base = FPK_HEADER.unpack_from(package)
    output = bytearray(package)
    for index in range(count):
        raw_name, offset, size, _, _ = FPK_RECORD.unpack_from(package, records + index * FPK_RECORD.size)
        if raw_name.split(b"\0", 1)[0].decode("ascii") == name:
            output[base + offset:base + offset + size] = expected
            break
    rebuilt = {path: bytes(data) for path, data in fpk_entries(output)}
    if rebuilt != {**members, name: expected} or len(package) != len(output):
        raise ValueError(f"Mission {mission} event payload failed readback")
    return bytes(output)


def tutorial_redirect(data, mission, opening, later):
    table = Xmb(data)
    original = f"Inter_mission_evt_{opening}"
    replacement = f"Inter_mission_evt_{later}"
    (source,) = [ref for ref in table.strings.values() if ref.text == original]
    (target,) = [ref for ref in table.strings.values() if ref.text == replacement]
    nodes = HEADER.unpack_from(data)[2]
    command = nodes + (source.node - 4) * NODE.size
    expected = [(1, 1, 4), (3, 4, 1), (4, 4, 1), (5, 4, mission)]
    if [NODE.unpack_from(data, command + index * NODE.size) for index in range(4)] != expected:
        raise ValueError(f"Unexpected turn event for {original} after mission {mission}")
    if NODE.unpack_from(data, source.value_offset - 4)[:2] != (6, 2):
        raise ValueError(f"Unexpected turn event argument for {original}")
    return redirect_turn_string(data, table, source, target)


def finale_redirect(data, opening_mission, late_mission, late_area):
    table = Xmb(data)
    nodes = HEADER.unpack_from(data)[2]
    references = []
    for previous, unlocked in ((opening_mission, opening_mission + 1), (late_mission - 1, late_mission)):
        (reference,) = [ref for ref in table.strings.values() if ref.text == str(unlocked)]
        row = nodes + (reference.node - 5) * NODE.size
        expected = [(1, 1, 5), (2, 6, 16777216), (3, 4, 2), (4, 4, 1), (5, 4, previous)]
        if ([NODE.unpack_from(data, row + index * NODE.size) for index in range(5)] != expected
                or NODE.unpack_from(data, reference.value_offset - 4)[:2] != (6, 2)):
            raise ValueError(f"Unexpected unlock of mission {unlocked} after mission {previous}")
        references.append(reference)
    source, target = references
    result = bytearray(redirect_turn_string(data, table, source, target))
    move = [(1, 1, 4), (3, 4, 14), (4, 4, 1), (5, 4, late_mission - 1)]
    (move_target,) = [
        ref for ref in table.strings.values()
        if ref.text == str(late_area) and ref.node >= 4
        and [NODE.unpack_from(data, nodes + index * NODE.size)
             for index in range(ref.node - 4, ref.node)] == move
    ]
    condition_offset = nodes + (move_target.node - 1) * NODE.size
    NODE.pack_into(result, condition_offset, 5, 4, opening_mission)
    return bytes(result)


def redirect_turn_string(data, table, source, target):
    result = bytearray(data)
    result[source.value_offset:source.value_offset + 4] = data[target.value_offset:target.value_offset + 4]
    expected_strings = {node: ref.text for node, ref in table.strings.items()}
    expected_strings[source.node] = target.text
    if {node: ref.text for node, ref in Xmb(result).strings.items()} != expected_strings:
        raise ValueError(f"Turn event redirect failed readback for {source.text}")
    return bytes(result)


def zeon_final_mission(data):
    table = Xmb(data)
    nodes = HEADER.unpack_from(data)[2]
    opening, approach, area = FINALE_ROUTES["zeon"]
    final = approach + 1
    # Apply the checked move to Mass Driver Base, then redirect the opening unlock to the final sortie.
    result = bytearray(finale_redirect(data, opening, approach, area))
    (first_unlock,) = [ref for ref in table.strings.values() if ref.text == str(opening + 1)]
    (final_unlock,) = [ref for ref in table.strings.values() if ref.text == str(final)]
    unlock_conditions = [NODE.unpack_from(data, nodes + index * NODE.size)
                         for index in range(final_unlock.node - 3, final_unlock.node)]
    if unlock_conditions != [(3, 4, 2), (4, 4, 1), (5, 4, approach)]:
        raise ValueError("Unexpected stock Zeon final mission unlock condition")
    result[first_unlock.value_offset:first_unlock.value_offset + 4] = data[final_unlock.value_offset:final_unlock.value_offset + 4]

    # Transfer the stock final loadout to the opening clear. Preserve the initial equipment scene.
    conditions = (
        (9, "glh_03", approach, opening),
        (11, "wg_gel_00_00", approach, opening),
        (11, "at_gel_00_01", approach, opening),
        (11, "sh_gel_05_00", approach, opening),
        (1, "Inter_mission_evt_sz000", opening, approach),
        (16, "s_evc_99_000", opening, approach),
        (1, "Inter_mission_evt_sz001", opening, approach),
        (1, "Inter_mission_evt_sz002", opening, approach),
    )
    for action, argument, before, after in conditions:
        matches = [ref for ref in table.strings.values() if ref.text == argument and ref.node >= 3
                   and [NODE.unpack_from(data, nodes + i * NODE.size) for i in range(ref.node - 3, ref.node)]
                   == [(3, 4, action), (4, 4, 1), (5, 4, before)]]
        if len(matches) != 1:
            raise ValueError(f"Unexpected Zeon turn condition for {argument}")
        NODE.pack_into(result, nodes + (matches[0].node - 1) * NODE.size, 5, 4, after)
    expected = {node: ref.text for node, ref in table.strings.items()}
    expected[first_unlock.node] = str(final)
    if {node: ref.text for node, ref in Xmb(result).strings.items()} != expected:
        raise ValueError("Zeon final mission redirect failed readback")
    return bytes(result)


def credits_dispatch(executable):
    # A normal result starts at 0x64E24. The branch at 0x64E50 already
    # selects Call_End_EFF or Call_End_ZEON from the active campaign.
    entry = 0x54E08
    normal = 0x54E24
    ending = 0x54E50
    if (executable[:4] != b"\x7fELF"
            or executable[entry:normal + 8] != bytes.fromhex(
                "2f8300017c0802a6f821ff81f8010090419e00382f830002419e00703861007080829a78")
            or executable[ending:ending + 0x14] != bytes.fromhex(
                "81629a68812b0000800928242f800000419e0058")):
        raise ValueError("Unexpected campaign result dispatcher in the executable")
    branch = struct.pack(">I", 0x48000000 | (ending - normal))
    return executable[:normal] + branch + executable[normal + len(branch):]


def prepare(source, output, write, late_tutorials=False, credits=False, finales=False, zeon_final=False):
    source, output = source.resolve(), output.resolve()
    if output.exists() or source in output.parents:
        raise ValueError("Choose a new preview directory outside the production build")
    manifest = json.loads((source / "build.json").read_text(encoding="utf-8"))
    if (manifest.get("title_id"), manifest.get("app_version")) != (DISC, "01.00"):
        raise ValueError("Expected a production BLJS10050 01.00 build")
    if "movie_diagnostic" in manifest or "intermission_diagnostic" in manifest:
        raise ValueError("Use a production build as the preview source")
    disc = source / DISC
    credits_executable = credits_dispatch((disc / EXECUTABLE).read_bytes()) if credits else None
    missions = ["0150", "0167"] if zeon_final else [*MISSIONS, *(LATE_CLEAR_EVENTS if finales else ())]
    with (disc / GAME_ARCHIVE).open("rb") as stream:
        archive = Archive(stream)
        changes = {}
        for mission in missions:
            path = f"game/mission_param/m{mission}_data.fpk"
            changes[path] = mission_preview(archive.read(archive.by_path[path]), mission)
            print(f"Mission {int(mission)} enters its original clear sequence after the opening movie", flush=True)
        if finales:
            for faction, (opening_mission, late_mission, late_area) in FINALE_ROUTES.items():
                path = f"game/lua_data/turn_event_sinario_{faction}.xmb"
                changes[path] = finale_redirect(archive.read(archive.by_path[path]), opening_mission, late_mission, late_area)
                print(f"Mission {opening_mission} unlocks mission {late_mission} and moves to area {late_area}", flush=True)
        if zeon_final:
            path = "game/lua_data/turn_event_sinario_zeon.xmb"
            changes[path] = zeon_final_mission(archive.read(archive.by_path[path]))
            print("Mission 150 unlocks mission 167 with the original Gelgoog loadout at Mass Driver Base", flush=True)
        if late_tutorials:
            for faction, (mission, opening, later) in LATE_TUTORIALS.items():
                path = f"game/lua_data/turn_event_sinario_{faction}.xmb"
                changes[path] = tutorial_redirect(archive.read(archive.by_path[path]), mission, opening, later)
                print(f"Mission {mission} previews scene {later} in the {opening} slot", flush=True)
    if not write:
        return
    manifest["intermission_diagnostic"] = {"source_build": manifest["build"], "missions": missions}
    if finales:
        manifest["intermission_diagnostic"]["finale_routes"] = {
            faction: {"opening_mission": opening, "late_mission": late, "late_area": area}
            for faction, (opening, late, area) in FINALE_ROUTES.items()
        }
    if late_tutorials:
        manifest["intermission_diagnostic"]["redirected_scenes"] = {
            opening: later for _, opening, later in LATE_TUTORIALS.values()
        }
    if credits:
        manifest["intermission_diagnostic"]["campaign_credits_on_result"] = True
    if zeon_final:
        manifest["intermission_diagnostic"]["zeon_final_route"] = {"opening_mission": 150, "final_mission": 167, "late_area": 17}
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="intermission-preview-", dir=output.parent) as temporary:
        stage = Path(temporary) / output.name
        for path in disc.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(disc)
            target = stage / DISC / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if relative == GAME_ARCHIVE:
                replace_game_members(path, target, changes)
            elif relative == EXECUTABLE and credits_executable is not None:
                target.write_bytes(credits_executable)
            else:
                os.link(path, target)
        (stage / "build.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="production build directory")
    parser.add_argument("output", type=Path, help="new diagnostic directory under work/source")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--late-tutorials", action="store_true", help="show the late tutorial scenes after the opening missions")
    mode.add_argument("--credits", action="store_true", help="show each faction's native credits after its opening mission")
    mode.add_argument("--finales", action="store_true", help="unlock each faction's last two missions and preview their clear sequences")
    mode.add_argument("--zeon-final", action="store_true", help="preview Zeon mission 167 immediately after the opening clear")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        prepare(args.source, args.output, args.write, args.late_tutorials, args.credits, args.finales, args.zeon_final)
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
