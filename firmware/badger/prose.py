"""A title bar over a few lines of text: the layout of the wordy screens.

This is the smallest font size, so it is for someone standing right in front of
you. LINES is all that fits; tools/provision.py checks text against it.
"""

from badger.canvas import INK, PAPER

HEADER_H = 14
PITCH = 12         # 8px text plus a 4px gap
LINES = 8
MARGIN = 4


def wrap(canvas, text):
    """The lines as drawn."""
    return canvas.wrap(text, canvas.width - 2 * MARGIN, 1)


def render(canvas, title, aside, text):
    canvas.clear(PAPER)
    w = canvas.width

    canvas.bar(0, 0, w, HEADER_H, INK)
    canvas.text(title, MARGIN, 3, 1, PAPER)
    canvas.text_right(canvas.truncate(aside, w // 2 - 8), w - MARGIN, 3, 1, PAPER)

    lines = wrap(canvas, text)[:LINES]
    free = canvas.height - HEADER_H
    y = HEADER_H + (free - (len(lines) * PITCH - 4)) // 2
    for line in lines:
        canvas.text(line, MARGIN, y, 1)
        y += PITCH
