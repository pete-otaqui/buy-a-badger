"""User stats: one big number, a few small ones, and a weekday activity grid.

Layout budget for a 250x122 panel:

    y=0    +------------------------------------------+
           | TITLE                            @handle |  14px reversed bar
    y=18   +--------------------+---------------------+
           |                    | label        value  |
           |   HERO (scaled)    | label        value  |  up to 4 rows
           |   hero label       | label        value  |
    y=86   +--------------------+---------------------+
           | . . # # . # # # . . # # # # # . # # # #  |  Mon-Fri x weeks,
    y=118  +------------------------------------------+  newest on the right

Everything comes from config "stats", so each badge can show different stats
(tools/provision.py fills it in from GitHub). The badge does no maths: values are
pre-formatted strings and "activity" is pre-bucketed, one char per weekday,
oldest first: '0' none, '1' some, '2' lots, anything else is blank (e.g. days
before someone joined).
"""

from badger.canvas import INK, PAPER

TITLE = "Stats"

HEADER_H = 14
SPLIT_X = 122      # left column: hero; right column: rows
GRID_Y = 88
CELL = 5           # one weekday square
PITCH = 6          # CELL plus a 1px gap
DAYS = 5           # rows in the grid: Mon-Fri


def render(canvas, ctx):
    canvas.clear(PAPER)
    w = canvas.width
    stats = ctx.get("stats") or {}

    # --- header
    canvas.bar(0, 0, w, HEADER_H, INK)
    canvas.text(canvas.truncate((stats.get("title") or "STATS").upper(), w // 2), 4, 3, 1, PAPER)
    handle = ctx.get("handle")
    if handle:
        canvas.text_right(canvas.truncate(handle, w // 2 - 8), w - 4, 3, 1, PAPER)

    # --- hero: the one number people read from across the room
    value = str(stats.get("value") or "--")
    scale = canvas.fit_scale(value, SPLIT_X - 8, (4, 3, 2, 1))
    label = canvas.wrap(stats.get("label") or "", SPLIT_X - 8, 1)[:2]
    block = canvas.text_height(scale) + 6 + len(label) * 10
    y = HEADER_H + (GRID_Y - 4 - HEADER_H - block) // 2
    canvas.text_center(value, y, scale, x=0, w=SPLIT_X)
    y += canvas.text_height(scale) + 6
    for line in label:
        canvas.text_center(line, y, 1, x=0, w=SPLIT_X)
        y += 10

    # --- rows: small supporting numbers
    canvas.vline(SPLIT_X, HEADER_H + 6, GRID_Y - HEADER_H - 12, INK)
    rows = (stats.get("rows") or [])[:4]
    y = HEADER_H + (GRID_Y - 4 - HEADER_H - len(rows) * 16) // 2 + 4
    for name, val in rows:
        val = str(val)
        canvas.text_right(val, w - 4, y, 1)
        room = w - 4 - canvas.text_width(val) - 8 - (SPLIT_X + 8)
        canvas.text(canvas.truncate(str(name), room), SPLIT_X + 8, y, 1)
        y += 16

    # --- activity grid, right-aligned so "now" is always at the right edge
    _grid(canvas, stats.get("activity") or "", stats.get("since") or "")


def _grid(canvas, activity, since):
    max_weeks = (canvas.width - 8 + 1) // PITCH
    weeks = min(max_weeks, (len(activity) + DAYS - 1) // DAYS)
    activity = activity[-weeks * DAYS:] if weeks else ""
    left = canvas.width - 4 - weeks * PITCH + 1

    for i, ch in enumerate(activity):
        week, day = divmod(i, DAYS)
        x = left + week * PITCH
        y = GRID_Y + day * PITCH
        if ch == "0":
            canvas.pixel(x + CELL // 2, y + CELL // 2, INK)
        elif ch == "1":
            canvas.fill_rect(x + 1, y + 1, CELL - 2, CELL - 2, INK)
        elif ch in "23456789":
            canvas.fill_rect(x, y, CELL, CELL, INK)

    # A short history leaves space on the left -- say why, rather than waste it.
    grid_h = DAYS * PITCH - 1
    if since and canvas.text_width(since) + 12 <= left:
        ty = GRID_Y + (grid_h - canvas.text_height(1)) // 2
        canvas.text_right(since, left - 8, ty, 1)
