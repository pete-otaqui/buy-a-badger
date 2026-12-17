"""Minimal 8-bit greyscale PNG writer -- no Pillow required.

250x122 at scale 4 is a ~120KB file; that is cheap enough that keeping the sim
dependency-free is worth more than the bytes saved by packing 1bpp.
"""

import struct
import zlib


def _chunk(tag, payload):
    body = tag + payload
    return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body))


def write_gray(path, pixels, width, height, scale=1):
    """`pixels(x, y)` returns 0 for ink or 1 for paper."""
    raw = bytearray()
    for y in range(height):
        row = bytearray()
        for x in range(width):
            row += b"\xff" if pixels(x, y) else b"\x00"
        if scale > 1:
            row = bytearray(byte for byte in row for _ in range(scale))
        for _ in range(scale):
            raw += b"\x00"  # filter type 0 (None) for this scanline
            raw += row
    header = struct.pack(">IIBBBBB", width * scale, height * scale, 8, 0, 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n")
        fh.write(_chunk(b"IHDR", header))
        fh.write(_chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        fh.write(_chunk(b"IEND", b""))
