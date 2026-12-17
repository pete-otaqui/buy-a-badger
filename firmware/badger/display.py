"""The device half: owns the panel driver, hands out a Canvas.

Everything hardware-specific about drawing lives here, so badger.canvas and
badger.screens stay portable. This module imports `framebuf` and the vendored
Waveshare driver, so it will not import under CPython -- sim/ never touches it.

Refresh model for e-paper:
  * show()                 -- full refresh. Clean, ~2s, visibly flashes.
  * show(partial=True)     -- fast partial update, needs a baseline first.
  * set_base()             -- writes the baseline a partial update diffs against.
Partial refreshes accumulate ghosting, so do a full one periodically; the
`refresh.full_every` config key drives that in main.py.
"""

import framebuf

from badger.canvas import Canvas, PAPER

# Visible area. The Landscape driver's framebuffer is 250x128 because 122 is
# padded up to a byte boundary, and its display() sends the rows bottom-up, so
# the padding is rows 0..5: the glass shows buffer rows 6..127. Canvas draws
# into its own 250x122 frame, which show() copies in PAD rows down.
WIDTH = 250
HEIGHT = 122
BUFFER_HEIGHT = 128
PAD = BUFFER_HEIGHT - HEIGHT


def new_buffer(width, height, buf=None):
    if buf is None:
        buf = bytearray((width + 7) // 8 * height)
    return framebuf.FrameBuffer(buf, width, height, framebuf.MONO_HLSB)


class Display:
    def __init__(self, fast=True, rotate=False):
        # Imported lazily so a missing driver is a clear error at the point of
        # use, not an import failure that takes the whole badge down.
        from badger.drivers.epd_2in13_v4 import (
            EPD_2in13_V4_Landscape,
            EPD_2in13_V4_Portrait,
        )

        # Constructing the Waveshare driver resets the panel and calls init().
        self.epd = EPD_2in13_V4_Portrait() if rotate else EPD_2in13_V4_Landscape()

        # Upstream bug: init_fast() calls self.SetWindow(), but both driver
        # classes only define SetWindows(). Every other call site uses the
        # plural, so the fast-init path raises AttributeError as shipped.
        # Aliased here rather than patched into drivers/, so re-vendoring stays
        # a clean copy -- see LICENSES/THIRD-PARTY.md.
        if not hasattr(self.epd, "SetWindow"):
            self.epd.SetWindow = self.epd.SetWindows

        if fast:
            self.epd.init_fast()
        # Same format as the driver's buffer, so the copy in _flush() is a
        # straight blit rather than a per-pixel conversion.
        self._frame = framebuf.FrameBuffer(
            bytearray(WIDTH * ((HEIGHT + 7) // 8)), WIDTH, HEIGHT, framebuf.MONO_VLSB
        )
        self.canvas = Canvas(self._frame, WIDTH, HEIGHT, new_buffer)
        self._has_base = False
        self.canvas.clear(PAPER)

    def _flush(self):
        self.epd.blit(self._frame, 0, PAD)

    def show(self, partial=False):
        self._flush()
        if partial and self._has_base:
            self.epd.displayPartial(self.epd.buffer)
        else:
            self.epd.display(self.epd.buffer)

    def set_base(self):
        """Commit the current frame as the baseline for later partial updates."""
        self._flush()
        self.epd.Display_Base(self.epd.buffer)
        self._has_base = True

    def clear(self):
        self.epd.Clear()
        self._has_base = False

    def sleep(self):
        """Deep-sleep the panel. The image stays on glass with no power."""
        self.epd.sleep()
