#!/usr/bin/env python3
"""Check the 26.4.1 Java server's protocol, advertised identity and ping response."""
import argparse
import json
import socket
import struct
import time

PROTOCOL = 779

def varint(n):
    if not 0 <= n <= 2**31 - 1:
        raise ValueError("expected positive packet length or ID")
    encoded = bytearray()
    while n >= 128:
        encoded.append(128 | (n & 127))
        n >>= 7
    encoded.append(n)
    return bytes(encoded)

def packet(payload):
    return varint(len(payload)) + payload

def read(stream, count):
    block = stream.read(count)
    if len(block) != count:
        raise EOFError("truncated Minecraft reply")
    return block

def number(stream):
    value = 0
    for shift in range(0, 35, 7):
        byte = read(stream, 1)[0]
        value |= (byte & 127) << shift
        if byte < 128:
            return value
    raise ValueError("invalid VarInt")

def check(host, port):
    with socket.create_connection((host, port), timeout=8) as conn, conn.makefile("rb") as stream:
        handshake = b"\0" + varint(PROTOCOL) + packet(host.encode()) + struct.pack(">H", port) + b"\1"
        conn.sendall(packet(handshake) + packet(b"\0"))
        size = number(stream)
        if size > 2097152 or number(stream) != 0:
            raise ValueError("invalid status packet")
        length = number(stream)
        if length + 1 + len(varint(length)) != size:
            raise ValueError("bad status length")
        reply = json.loads(read(stream, length))
        version = reply["version"]
        if version["protocol"] != PROTOCOL or version["name"] != "Palladium 26.4.1":
            raise ValueError(f"unexpected server version {version}")
        sent = time.monotonic_ns()
        ping = b"\1" + struct.pack(">Q", sent)
        conn.sendall(packet(ping))
        if number(stream) != len(ping) or read(stream, len(ping)) != ping:
            raise ValueError("invalid pong")
        return {"version": version, "online": reply["players"]["online"],
                "rtt_ms": round((time.monotonic_ns() - sent) / 1e6, 2)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    args = parser.parse_args()
    print(json.dumps(check(args.host, args.port)))
