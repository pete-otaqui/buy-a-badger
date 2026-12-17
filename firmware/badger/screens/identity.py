"""The default badge face: who you are, readable across a room.

Layout budget for a 250x122 panel:

    y=0    +------------------------------------------+
           |  ORG                                     |  12px header rule
    y=16   +------------------------------------------+
           |                                          |
           |              NAME (auto-scaled)          |  the room reads this
           |                                          |
    y=100  +------------------------------------------+
           | @handle                        event     |  22px reversed bar
    y=122  +------------------------------------------+
"""

from badger.canvas import INK, PAPER

TITLE = "Identity"

BAR_H = 22
HEADER_H = 16
LEADING = 4    # vertical gap between wrapped name lines


def render(canvas, ctx):
    canvas.clear(PAPER)
    w = canvas.width

    # --- header: org
    org = canvas.truncate(ctx.get("org").upper(), w - 8)
    if org:
        canvas.text(org, 4, 3)
        canvas.hline(0, HEADER_H - 3, w, INK)

    # --- name: biggest scale that fits the free box, wrapping if that helps
    free_top = HEADER_H if org else 0
    free_h = canvas.height - BAR_H - free_top

    name = ctx.get("name") or "Your Name"
    scale, lines = canvas.fit_block(name, w - 8, free_h - 8, max_lines=2, leading=LEADING)

    block_h = len(lines) * canvas.text_height(scale) + (len(lines) - 1) * LEADING
    y = free_top + (free_h - block_h) // 2

    for line in lines:
        canvas.text_center(line, y, scale)
        y += canvas.text_height(scale) + LEADING

    # --- footer: reversed-out bar for contrast at a glance
    bar_y = canvas.height - BAR_H
    canvas.bar(0, bar_y, w, BAR_H, INK)
    text_y = bar_y + (BAR_H - canvas.text_height(1)) // 2
    handle = ctx.get("handle")
    if handle:
        canvas.text(canvas.truncate(handle, w // 2 - 8), 4, text_y, 1, PAPER)
    event = ctx.get("event")
    if event:
        canvas.text_right(canvas.truncate(event, w // 2 - 8), w - 4, text_y, 1, PAPER)
