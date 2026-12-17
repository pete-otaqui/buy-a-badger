"""A pure-Python stand-in for MicroPython's framebuf.FrameBuffer (MONO_HLSB).

The point is fidelity, not speed: this reimplements the subset of framebuf that
badger.canvas uses, with the same bit packing, the same silent clipping and the
same 8x8 font, so a PNG out of the sim matches what the panel will show.

Deliberately dependency-free -- `just sim` works with a stock python3.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import font8x8  # noqa: E402


class MonoHLSB:
    """framebuf.FrameBuffer(buf, w, h, framebuf.MONO_HLSB) in Python."""

    def __init__(self, buf, width, height):
        self.stride = (width + 7) // 8
        if len(buf) < self.stride * height:
            raise ValueError("buffer too small: need %d bytes" % (self.stride * height))
        self.buf = buf
        self.width = width
        self.height = height

    # --- pixel access ---------------------------------------------------

    def pixel(self, x, y, c=None):
        if not (0 <= x < self.width and 0 <= y < self.height):
            return None
        index = y * self.stride + (x >> 3)
        mask = 0x80 >> (x & 7)
        if c is None:
            return 1 if self.buf[index] & mask else 0
        if c & 1:
            self.buf[index] |= mask
        else:
            self.buf[index] &= ~mask & 0xFF
        return None

    # --- shapes ---------------------------------------------------------

    def fill(self, c):
        self.buf[:] = b"\xff" * len(self.buf) if c & 1 else b"\x00" * len(self.buf)

    def fill_rect(self, x, y, w, h, c):
        # Match framebuf: clip rather than raise, and ignore empty rects.
        if w <= 0 or h <= 0:
            return
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.width, x + w), min(self.height, y + h)
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                self.pixel(xx, yy, c)

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def rect(self, x, y, w, h, c, fill=False):
        if fill:
            self.fill_rect(x, y, w, h, c)
            return
        self.hline(x, y, w, c)
        self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c)
        self.vline(x + w - 1, y, h, c)

    def line(self, x1, y1, x2, y2, c):
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        while True:
            self.pixel(x1, y1, c)
            if x1 == x2 and y1 == y2:
                return
            e2 = err * 2
            if e2 > -dy:
                err -= dy
                x1 += sx
            if e2 < dx:
                err += dx
                y1 += sy

    # --- text and blitting ----------------------------------------------

    def text(self, s, x, y, c=1):
        for ch in s:
            code = ord(ch)
            # framebuf substitutes glyph 127 for anything out of range.
            if code < font8x8.FIRST or code >= font8x8.FIRST + font8x8.COUNT:
                code = font8x8.FIRST + font8x8.COUNT - 1
            glyph = font8x8.GLYPHS[code - font8x8.FIRST]
            for col in range(8):
                bits = glyph[col]
                row = 0
                while bits:
                    if bits & 1:
                        self.pixel(x + col, y + row, c)
                    bits >>= 1
                    row += 1
            x += 8

    def blit(self, source, x, y, key=-1):
        for sy in range(source.height):
            for sx in range(source.width):
                value = source.pixel(sx, sy)
                if value == key:
                    continue
                self.pixel(x + sx, y + sy, value)


def new_buffer(width, height, buf=None):
    """Factory matching the signature badger.canvas.Canvas expects."""
    if buf is None:
        buf = bytearray((width + 7) // 8 * height)
    return MonoHLSB(buf, width, height)
