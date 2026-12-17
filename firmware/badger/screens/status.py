"""Diagnostics screen: what the badge thinks is going on.

Worth having on a badge you will be debugging in a hallway with no laptop.
Every field degrades to "--" rather than failing, because ctx.battery is
allowed to be None.
"""

from badger.canvas import INK, PAPER

TITLE = "Status"


def render(canvas, ctx):
    canvas.clear(PAPER)
    w = canvas.width

    canvas.bar(0, 0, w, 16, INK)
    canvas.text("STATUS", 4, 4, 1, PAPER)
    if ctx.simulated:
        canvas.text_right("SIM", w - 4, 4, 1, PAPER)

    rows = [
        ("name", ctx.get("name")),
        ("battery", _volts(ctx.battery)),
        ("screen", _screen(ctx)),
        ("boots", str((ctx.state.get("boots") if ctx.state else 0) or 0)),
    ]

    y = 22
    for label, value in rows:
        canvas.text(label, 4, y, 1)
        canvas.text_right(canvas.truncate(str(value), w - 80, 1), w - 4, y, 1)
        y += 16


def _volts(battery):
    if battery is None:
        return "--"
    return "%.2fV" % battery


def _screen(ctx):
    if not ctx.state:
        return "--"
    from badger.screens import names
    order = names(ctx.config)
    index = ctx.state.get("screen", 0) or 0
    if 0 <= index < len(order):
        return "%s (%d/%d)" % (order[index], index + 1, len(order))
    return str(index)
