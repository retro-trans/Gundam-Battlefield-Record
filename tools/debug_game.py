"""Drive the Battlefield Record 01.00 pad and capture both 720p display buffers."""

import argparse
from datetime import datetime
import os
from pathlib import Path
import struct
import time

from gdb_ps3 import DEFAULT_PORT, REGISTER_LR, REGISTER_PC, Stub, integer


# BLJS-10050 01.00 instructions immediately after cellPadGetData.
PAD_RETURN = 0x4142D8
PAD_INSTRUCTION = bytes.fromhex("e8410028")
PAD_PORT_REGISTER = 30
PAD_BUFFER_REGISTER = 31
PAD_BUFFER_OFFSET = 0x2AA8
PAD_LEN, PAD_DIGITAL = struct.Struct(">I"), struct.Struct(">HH")

# RPCS3 sys_rsx_context_attribute operation 0x104 at 720p.
DISPLAY_BUFFERS = (0xC0A10000, 0xC0DD0000)
DISPLAY_SIZE = (1280, 720)
DISPLAY_PITCH = 0x1400
STACK_CHECK_BYTES = 0x100

BUTTONS = {"start": (0x08, 0), "up": (0x10, 0), "right": (0x20, 0), "down": (0x40, 0),
           "left": (0x80, 0), "triangle": (0, 0x10), "circle": (0, 0x20),
           "cross": (0, 0x40), "square": (0, 0x80)}


def inject(stub, button, frames):
    if stub.read_memory(PAD_RETURN, 4) != PAD_INSTRUCTION:
        raise ValueError("Pad call site differs from the BLJS-10050 01.00 binary")
    stub.expect_ok(f"Z0,{PAD_RETURN:x},4")
    try:
        for frame in range(frames * 2):
            for _ in range(8):
                stub.resume()
                stub.wait_for_stop(10)
                if stub.get_register(REGISTER_PC) != PAD_RETURN:
                    raise ValueError("Stopped at a location other than the pad call site")
                if stub.get_register(PAD_PORT_REGISTER) == 0 and stub.get_register(3) == 0:
                    break
            else:
                raise TimeoutError("The game did not return pad data for port 0")
            address = stub.get_register(PAD_BUFFER_REGISTER) + PAD_BUFFER_OFFSET
            original = stub.read_memory(address, 12)
            length = PAD_LEN.unpack_from(original)[0]
            if length > 64:
                raise ValueError("Pad structure contains an unexpected report length")
            down = frame < frames
            first, second = PAD_DIGITAL.unpack_from(original, 8)
            left, right = BUTTONS[button]
            bits = (first | left, second | right) if down else (first & ~left, second & ~right)
            stub.write_memory(address + 8, PAD_DIGITAL.pack(*bits))
            if not length:
                stub.write_memory(address, PAD_LEN.pack(8))
        print(f"Injected {button} for {frames} pad polls and released it", flush=True)
    finally:
        stub.expect_ok(f"z0,{PAD_RETURN:x},4")


def capture(stub, output, first_row=0, rows=DISPLAY_SIZE[1]):
    from PIL import Image

    width, height = DISPLAY_SIZE
    if first_row < 0 or rows < 1 or first_row + rows > height:
        raise ValueError(f"Capture rows must fit within the {height}-pixel display")
    suffix = "" if rows == height else f"-y{first_row}-{rows}"
    captured = False
    for index, address in enumerate(DISPLAY_BUFFERS):
        try:
            data = stub.read_memory(address + DISPLAY_PITCH * first_row, DISPLAY_PITCH * rows)
        except ValueError as error:
            print(f"Display buffer {index} at {address:#010x} is unavailable: {error}", flush=True)
            continue
        if not captured:
            output.mkdir(parents=True, exist_ok=False)
            captured = True
        frame = Image.frombytes("RGBA", (width, rows), data, "raw", "ARGB", DISPLAY_PITCH).convert("RGB")
        path = output / f"buffer-{index}{suffix}.png"
        frame.save(path)
        print(f"{path} {'nonblack' if frame.getbbox() else 'black'}", flush=True)
    if not captured:
        raise ValueError("Neither 720p display buffer is readable")


def capture_directory(root):
    return root / datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def trace(stub, addresses, hits):
    active = []
    observed = set()
    try:
        for address in sorted(set(addresses)):
            if address % 4:
                raise ValueError(f"Unaligned instruction address {address:#x}")
            stub.expect_ok(f"Z0,{address:x},4")
            active.append(address)
        for _ in range(hits):
            stub.resume()
            stub.wait_for_stop(10)
            pc = stub.get_register(REGISTER_PC)
            if pc not in active:
                for thread in stub.threads():
                    stub.expect_ok(f"Hg{thread}")
                    pc = stub.get_register(REGISTER_PC)
                    if pc in active:
                        break
                else:
                    raise ValueError(f"Stopped outside the requested trace points at {pc:#x}")
            lr = stub.get_register(REGISTER_LR)
            if (pc, lr) in observed:
                continue
            observed.add((pc, lr))
            arguments = [stub.get_register(reg) for reg in range(3, 7)]
            fields = " ".join(f"r{n}={v:#x}" for n, v in enumerate(arguments, 3))
            if 0x10000 <= arguments[0] <= 0xFFFFFFE0:
                try:
                    fields += f" [r3]={stub.read_memory(arguments[0], 32).hex()}"
                except ValueError:
                    fields += " [r3]=unreadable"
            print(f"PC {pc:#010x} LR {lr:#010x} {fields}", flush=True)
    finally:
        for address in active:
            stub.expect_ok(f"z0,{address:x},4")
        if active:
            stub.expect_ok("Hg0")


def inspect_halt(stub, ranges):
    if stub.running:
        raise ValueError("A stopped debugger is required")
    threads = stub.threads()
    if not threads:
        raise ValueError("RPCS3 did not report any PPU threads")
    clear = True
    try:
        for thread in threads:
            try:
                stub.expect_ok(f"Hg{thread}")
                pc, lr, sp = (stub.get_register(reg) for reg in (REGISTER_PC, REGISTER_LR, 1))
            except ValueError as error:
                print(f"PPU {int(thread, 16):#x} registers could not be inspected ({error})", flush=True)
                clear = False
                continue

            print(f"PPU {int(thread, 16):#x} PC={pc:#x} LR={lr:#x} SP={sp:#x}", flush=True)
            locations = [("PC", pc), ("LR", lr)]
            try:
                if sp < 0x10000 or sp + STACK_CHECK_BYTES > 0x100000000 or sp % 16:
                    raise ValueError(f"invalid PPU stack pointer {sp:#x}")
                stack = stub.read_memory(sp, STACK_CHECK_BYTES)
            except ValueError as error:
                print(f"  Stack could not be inspected ({error})", flush=True)
                clear = False
            else:
                locations.extend((f"stack+{index * 4:#04x}", word)
                                 for index, (word,) in enumerate(struct.iter_unpack(">I", stack)))
            for label, address in locations:
                if any(start <= address < end for start, end in ranges):
                    print(f"  {label} points into a checked range at {address:#x}", flush=True)
                    clear = False
        if threads != stub.threads():
            raise ValueError("PPU thread list changed while inspecting the halt")
    finally:
        stub.expect_ok("Hg0")
    print("No references found in sampled PPU contexts" if clear else "Halt check did not clear", flush=True)
    return clear


def check_range(start, end):
    lower, upper = integer(start), integer(end)
    if not 0 <= lower < upper <= 0x100000000:
        raise ValueError("Use an increasing range of PS3 addresses")
    return lower, upper


def interactive(stub, output, frames, trace_hits):
    print("Enter BUTTON [POLLS], capture [FIRST_ROW ROWS], trace ADDRESS, check START END, or quit. "
          "The game runs between commands.",
          flush=True)
    if not stub.running:
        stub.resume()
    while True:
        try:
            command = input("gundam> ").strip().lower().split()
        except EOFError:
            return
        if not command:
            continue
        action = command[0]
        if action == "quit":
            return
        if action == "trace" and len(command) == 1:
            print("Give at least one instruction address.")
            continue
        if action == "check" and len(command) != 3:
            print("Give the start address and exclusive end address.")
            continue
        if action == "capture" and len(command) not in (1, 3):
            print("Give both the first row and the row count, or leave them blank for a full frame.")
            continue
        if action not in BUTTONS and action not in ("capture", "trace", "check"):
            print("Button names: " + ", ".join(BUTTONS))
            continue
        stub.stop()
        try:
            if action == "capture":
                capture(stub, capture_directory(output), *map(integer, command[1:]))
            elif action == "trace":
                trace(stub, list(map(integer, command[1:])), trace_hits)
            elif action == "check":
                inspect_halt(stub, [check_range(*command[1:])])
            else:
                count = int(command[1]) if len(command) == 2 else frames
                if len(command) > 2 or not 1 <= count <= 120:
                    raise ValueError("Specify 1–120 pad polls")
                inject(stub, action, count)
        except (ValueError, TimeoutError) as error:
            print(error, flush=True)
        finally:
            if not stub.running:
                stub.resume()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=os.environ.get("GUNDAM0081_GDB_PORT", DEFAULT_PORT))
    parser.add_argument("--press", choices=BUTTONS, action="append", default=[])
    parser.add_argument("--frames", type=int, default=4)
    parser.add_argument("--settle", type=float, default=0.75)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--trace", type=integer, action="append", default=[])
    parser.add_argument("--check-range", nargs=2, action="append", metavar=("START", "END"), default=[],
                        help="inspect every reported PPU thread for references to a code range")
    parser.add_argument("--hits", type=int, default=8)
    parser.add_argument("--interactive", action="store_true", help="keep a debugger connection open across commands")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.frames < 1 or args.hits < 1 or not 0 <= args.settle <= 30:
        parser.error("Require positive poll and trace counts and 0–30 seconds of settling time")
    if args.interactive and not args.capture:
        parser.error("Provide a capture folder for the interactive session")
    if not args.press and not args.capture and not args.trace and not args.check_range:
        parser.error("Specify --press, --capture, --trace, or --check-range")
    try:
        ranges = [check_range(*bounds) for bounds in args.check_range]
    except ValueError as error:
        parser.error(str(error))
    print(f"Pad {args.press}, capture {args.capture}, check {[(hex(start), hex(end)) for start, end in ranges]}")
    if not args.apply:
        return
    try:
        stub = Stub(args.port)
        try:
            for button in args.press:
                inject(stub, button, args.frames)
                stub.resume()
                time.sleep(args.settle)
                stub.stop()
            if args.trace:
                trace(stub, args.trace, args.hits)
            if ranges and not inspect_halt(stub, ranges):
                parser.exit(2)
            if args.interactive:
                interactive(stub, args.capture, args.frames, args.hits)
            elif args.capture:
                capture(stub, capture_directory(args.capture))
        finally:
            try:
                if not stub.running:
                    stub.resume()
            finally:
                stub.close()
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
