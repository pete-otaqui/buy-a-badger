"""A QR card: scan it to find out how to make one of these badges.

The code is generated on your laptop (`just qr`, from config "url") and blitted here as a
1-bit PBM. Encoding QR on-device would mean carrying an encoder in flash to
redraw an image that changes roughly never.
"""

from badger.canvas import INK, PAPER, parse_pbm

TITLE = "QR"
ASSET = "badger/assets/qr.pbm"
GUTTER = 10


def render(canvas, ctx):
    canvas.clear(PAPER)
    w, h = canvas.width, canvas.height

    try:
        with open(ASSET, "rb") as fh:
            data = fh.read()
        qw, qh, _ = parse_pbm(data)
    except (OSError, ValueError) as exc:
        _placeholder(canvas, exc)
        return

    x = max(2, (h - qw) // 2)  # square code, inset like the vertical margin
    canvas.blit_pbm(data, x, max(0, (h - qh) // 2))

    text_x = x + qw + GUTTER
    avail = w - text_x - 4
    if avail < 7 * 8:  # no room for a useful caption; the code alone will do
        return

    # A space after each slash, so a long address wraps there and not mid-word.
    caption = ctx.get("url").split("://")[-1].replace("/", "/ ")
    lines = canvas.wrap(caption, avail, 1)[:4]

    block = 16 + len(lines) * (canvas.text_height(1) + 3)
    y = max(4, (h - block) // 2)
    canvas.text("SCAN ME", text_x, y, 1, INK)
    canvas.hline(text_x, y + 11, canvas.text_width("SCAN ME", 1), INK)
    y += 18
    for line in lines:
        canvas.text(line, text_x, y, 1)
        y += canvas.text_height(1) + 3


def _placeholder(canvas, exc):
    canvas.rect(4, 4, canvas.width - 8, canvas.height - 8, INK)
    canvas.text_center("NO QR ASSET", 28, 2)
    canvas.text_center('run: just qr', 58, 1)
    canvas.text_center(canvas.truncate(str(exc), canvas.width - 16, 1), 76, 1)
