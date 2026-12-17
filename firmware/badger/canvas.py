"""Layout and drawing on the badge's 1-bit canvas.

This module is the *only* drawing API screens are allowed to touch. Every
primitive is delegated to a framebuf-compatible backend, which is what lets the
same screen code render to the e-paper panel on the Pico and to a PNG on your
laptop (see sim/).

So: no `machine`, no `framebuf`, no `network` imports in here, ever. If you
find yourself wanting one, it belongs in display.py instead.

Colour convention follows the Waveshare driver: 0x00 is black ink, 0xff is
white paper. framebuf only looks at bit 0, so INK/PAPER below are 0/1.
"""

INK = 0
PAPER = 1

FONT_W = 8
FONT_H = 8


class Canvas:
    """Drawing surface with text layout helpers.

    `fb` is a framebuf-compatible object. `new_buffer(w, h, buf=None)` must
    return another one, used for scaled text and image blits.
    """

    def __init__(self, fb, width, height, new_buffer):
        self.fb = fb
        self.width = width
        self.height = height
        self._new_buffer = new_buffer

    # --- primitives ----------------------------------------------------

    def clear(self, c=PAPER):
        self.fb.fill(c)

    def pixel(self, x, y, c=INK):
        self.fb.pixel(x, y, c)

    def hline(self, x, y, w, c=INK):
        self.fb.hline(x, y, w, c)

    def vline(self, x, y, h, c=INK):
        self.fb.vline(x, y, h, c)

    def line(self, x1, y1, x2, y2, c=INK):
        self.fb.line(x1, y1, x2, y2, c)

    def rect(self, x, y, w, h, c=INK):
        self.fb.rect(x, y, w, h, c)

    def fill_rect(self, x, y, w, h, c=INK):
        self.fb.fill_rect(x, y, w, h, c)

    def blit(self, fb, x, y):
        self.fb.blit(fb, x, y)

    # --- text ----------------------------------------------------------

    def text_width(self, s, scale=1):
        return len(s) * FONT_W * scale

    def text_height(self, scale=1):
        return FONT_H * scale

    def text(self, s, x, y, scale=1, c=INK):
        """Draw `s` with its top-left at (x, y), magnified `scale` times."""
        if scale == 1:
            self.fb.text(s, x, y, c)
            return
        if not s:
            return
        w = len(s) * FONT_W
        tmp = self._new_buffer(w, FONT_H)
        tmp.fill(0)
        tmp.text(s, 0, 0, 1)
        for ty in range(FONT_H):
            for tx in range(w):
                if tmp.pixel(tx, ty):
                    self.fb.fill_rect(x + tx * scale, y + ty * scale, scale, scale, c)

    def text_center(self, s, y, scale=1, c=INK, x=0, w=None):
        """Horizontally centre `s` within [x, x + w) -- the full width by default."""
        if w is None:
            w = self.width - x
        self.text(s, x + (w - self.text_width(s, scale)) // 2, y, scale, c)

    def text_right(self, s, x, y, scale=1, c=INK):
        """Draw `s` so that it *ends* at x."""
        self.text(s, x - self.text_width(s, scale), y, scale, c)

    # --- text fitting --------------------------------------------------

    def fit_scale(self, s, max_w, scales):
        """Largest scale from `scales` (descending) at which `s` fits in max_w."""
        for scale in scales:
            if self.text_width(s, scale) <= max_w:
                return scale
        return scales[-1]

    def fit_block(self, s, max_w, max_h, scales=(8, 6, 5, 4, 3, 2, 1), max_lines=2, leading=4):
        """Pick the largest scale at which `s` fits in a max_w x max_h box.

        Unlike fit_scale this is allowed to wrap, which matters a lot on a
        badge: "Pete Otaqui" on one line is scale 2, but split over two lines
        it is scale 4 -- twice the height, and that is the difference between
        legible across a room and not.

        Returns (scale, lines).
        """
        for scale in scales:
            lines = self.wrap(s, max_w, scale)
            if len(lines) > max_lines:
                continue
            if any(self.text_width(line, scale) > max_w for line in lines):
                continue
            height = len(lines) * self.text_height(scale) + (len(lines) - 1) * leading
            if height <= max_h:
                return scale, lines
        # Nothing fits: smallest scale, clipped to max_lines. Better a truncated
        # name than a screen that overflows into the footer bar.
        scale = scales[-1]
        return scale, self.wrap(s, max_w, scale)[:max_lines]

    def wrap(self, s, max_w, scale=1):
        """Greedy word-wrap into a list of lines that each fit `max_w` pixels."""
        per_line = max(1, max_w // (FONT_W * scale))
        lines = []
        for paragraph in s.split("\n"):
            line = ""
            for word in paragraph.split():
                candidate = word if not line else line + " " + word
                if len(candidate) <= per_line:
                    line = candidate
                    continue
                if line:
                    lines.append(line)
                # A single word longer than the line gets hard-broken.
                while len(word) > per_line:
                    lines.append(word[:per_line])
                    word = word[per_line:]
                line = word
            lines.append(line)
        return lines

    def truncate(self, s, max_w, scale=1, ellipsis="..."):
        per_line = max(1, max_w // (FONT_W * scale))
        if len(s) <= per_line:
            return s
        keep = per_line - len(ellipsis)
        return s[:keep] + ellipsis if keep > 0 else s[:per_line]

    # --- composites ----------------------------------------------------

    def invert_rect(self, x, y, w, h):
        """Flip every pixel in a region. Cheap way to get a reversed-out bar."""
        for yy in range(y, min(y + h, self.height)):
            for xx in range(x, min(x + w, self.width)):
                self.fb.pixel(xx, yy, PAPER if self.fb.pixel(xx, yy) == INK else INK)

    def bar(self, x, y, w, h, c=INK):
        """Solid bar you can draw reversed-out text onto."""
        self.fill_rect(x, y, w, h, c)

    def blit_pbm(self, data, x, y):
        """Blit a binary PBM (P4) image. Returns (w, h) of what was drawn.

        P4 packs rows MSB-first, padded to whole bytes -- the same layout as
        framebuf.MONO_HLSB -- so the pixels only need inverting, since PBM
        calls 1 "black" and we call 0 "ink".
        """
        w, h, pixels = parse_pbm(data)
        buf = bytearray(len(pixels))
        for i, byte in enumerate(pixels):
            buf[i] = byte ^ 0xFF
        self.blit(self._new_buffer(w, h, buf), x, y)
        return w, h


def parse_pbm(data):
    """Parse a binary PBM (P4). Returns (width, height, packed_rows)."""
    if not data.startswith(b"P4"):
        raise ValueError("not a binary PBM (expected magic P4)")
    fields = []
    i = 2
    while len(fields) < 2:
        while i < len(data) and data[i : i + 1].isspace():
            i += 1
        if data[i : i + 1] == b"#":  # comment runs to end of line
            while i < len(data) and data[i : i + 1] != b"\n":
                i += 1
            continue
        start = i
        while i < len(data) and not data[i : i + 1].isspace():
            i += 1
        fields.append(int(data[start:i]))
    w, h = fields
    expected = (w + 7) // 8 * h
    i += 1  # the spec allows exactly one whitespace byte before the raster
    # ...but be forgiving about a sloppy writer adding more. The raster length
    # is known exactly, so extra bytes here can only be header padding -- when
    # the remainder already matches `expected` we skip nothing and never eat a
    # legitimate 0x20 pixel byte.
    while len(data) - i > expected and data[i : i + 1].isspace():
        i += 1
    pixels = data[i : i + expected]
    if len(pixels) != expected:
        raise ValueError("truncated PBM: want %d raster bytes, got %d" % (expected, len(pixels)))
    return w, h, pixels
