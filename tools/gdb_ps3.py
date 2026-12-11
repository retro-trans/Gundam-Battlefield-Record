"""Inspect and trace the project RPCS3 instance over its local GDB server."""

import argparse
import os
import re
import select
import socket


DEFAULT_PORT = 24881
CHUNK_SIZE = 0x8F0
REGISTER_PC = 64
REGISTER_LR = 67


class Stub:
    def __init__(self, port):
        self.socket = socket.create_connection(("127.0.0.1", port), timeout=5)
        self.buffer = bytearray()
        self.running = False

    def read_exact(self, length):
        while len(self.buffer) < length:
            chunk = self.socket.recv(8192)
            if not chunk:
                raise ConnectionError("RPCS3 disconnected")
            self.buffer.extend(chunk)
        result = bytes(self.buffer[:length])
        del self.buffer[:length]
        return result

    def read_to(self, delimiter):
        while (end := self.buffer.find(delimiter)) < 0:
            chunk = self.socket.recv(8192)
            if not chunk:
                raise ConnectionError("RPCS3 disconnected")
            self.buffer.extend(chunk)
        result = bytes(self.buffer[:end])
        del self.buffer[:end + len(delimiter)]
        return result

    def send(self, command):
        data = command.encode("ascii")
        framed = b"$" + data + b"#" + f"{sum(data) & 255:02x}".encode("ascii")
        for _ in range(3):
            self.socket.sendall(framed)
            reply = self.read_exact(1)
            if reply == b"+":
                return
            if reply != b"-":
                raise ConnectionError(f"Unexpected acknowledgment {reply!r}")
        raise ConnectionError("RPCS3 rejected the GDB packet")

    def receive(self):
        self.read_to(b"$")
        escaped = self.read_to(b"#")
        if sum(escaped) & 255 != int(self.read_exact(2), 16):
            self.socket.sendall(b"-")
            raise ConnectionError("Invalid GDB packet checksum")
        self.socket.sendall(b"+")
        unpacked = bytearray()
        items = iter(escaped)
        for byte in items:
            unpacked.append(next(items) ^ 0x20 if byte == 0x7D else byte)
        return unpacked.decode("ascii")

    def call(self, command):
        self.send(command)
        response = self.receive()
        if len(response) == 3 and response.startswith("E"):
            raise ValueError(f"RPCS3 rejected {command.split(':', 1)[0]} ({response})")
        return response

    def expect_ok(self, command):
        if self.call(command) != "OK":
            raise ValueError(f"RPCS3 did not accept {command.split(':', 1)[0]}")

    def read_memory(self, address, size):
        chunks = []
        for offset in range(0, size, CHUNK_SIZE):
            length = min(size - offset, CHUNK_SIZE)
            chunk = bytes.fromhex(self.call(f"m{address + offset:x},{length:x}"))
            if len(chunk) != length:
                raise ValueError(f"Short memory read at {address + offset:#x}")
            chunks.append(chunk)
        return b"".join(chunks)

    def write_memory(self, address, data):
        for offset in range(0, len(data), CHUNK_SIZE):
            chunk = data[offset:offset + CHUNK_SIZE]
            self.expect_ok(f"M{address + offset:x},{len(chunk):x}:{chunk.hex()}")

    def get_register(self, number):
        return int(self.call(f"p{number:x}"), 16)

    def threads(self):
        result = self.call("qfThreadInfo")
        threads = []
        while result.startswith("m"):
            final_page = result.endswith("l")
            page = (result[1:-1] if final_page else result[1:]).split(",")
            if not all(re.fullmatch(r"[0-9a-fA-F]+", thread) for thread in page):
                raise ValueError(f"Invalid PPU thread list: {result}")
            threads.extend(page)
            if final_page:
                return threads
            result = self.call("qsThreadInfo")
        if result != "l":
            raise ValueError("RPCS3 did not terminate the PPU thread list")
        return threads

    def set_register(self, number, value):
        width = 8 if number in (66, 69, 70) else 16
        self.expect_ok(f"P{number:x}={value:0{width}x}")

    def resume(self):
        self.send("vCont;c")
        self.running = True

    def stop(self):
        # RPCS3 may already be waiting for acknowledgment of a stop packet.
        # An interrupt in that state is interpreted as an invalid acknowledgment.
        if not self.buffer and not select.select([self.socket], [], [], 0)[0]:
            self.socket.sendall(b"\x03")
        response = self.receive()
        self.running = False
        return response

    def wait_for_stop(self, timeout):
        if not self.buffer and not select.select([self.socket], [], [], timeout)[0]:
            self.stop()
            raise TimeoutError("No breakpoint hit before the timeout")
        response = self.receive()
        self.running = False
        return response

    def close(self):
        self.socket.close()


def integer(text):
    return int(text, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=os.environ.get("GUNDAM0081_GDB_PORT", DEFAULT_PORT))
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("status")
    commands.add_parser("registers")
    peek = commands.add_parser("read")
    peek.add_argument("address", type=integer)
    peek.add_argument("length", type=integer)
    poke = commands.add_parser("write")
    poke.add_argument("address", type=integer)
    poke.add_argument("data", type=bytes.fromhex)
    poke.add_argument("--apply", action="store_true")
    write_register = commands.add_parser("set-register")
    write_register.add_argument("number", type=integer)
    write_register.add_argument("value", type=integer)
    write_register.add_argument("--apply", action="store_true")
    reset = commands.add_parser("reset")
    reset.add_argument("addresses", type=integer, nargs="*")
    args = parser.parse_args()

    try:
        stub = Stub(args.port)
        try:
            if args.action == "status":
                print("Stop", stub.call("?"), "PPU threads", stub.call("qfThreadInfo"))
            elif args.action == "registers":
                print(f"PC {stub.get_register(REGISTER_PC):#010x} LR {stub.get_register(REGISTER_LR):#010x}")
                print(stub.call("g"))
            elif args.action == "read":
                print(stub.read_memory(args.address, args.length).hex(" "))
            elif args.action == "write":
                print(f"{args.address:#010x} {stub.read_memory(args.address, len(args.data)).hex()} -> {args.data.hex()}")
                if args.apply:
                    stub.write_memory(args.address, args.data)
            elif args.action == "set-register":
                print(f"Register {args.number} {stub.get_register(args.number):#x} -> {args.value:#x}")
                if args.apply:
                    stub.set_register(args.number, args.value)
            elif args.action == "reset":
                for address in args.addresses:
                    stub.expect_ok(f"z0,{address:x},4")
        finally:
            try:
                stub.resume()
            finally:
                stub.close()
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
