# 0002 — The simulator is pixel-exact, not approximate

**Status:** accepted

## Context

A simulator you cannot trust is worse than none: you tune a layout on the
laptop, flash it, and the text is a different size. The temptation is to render
sim text with a desktop font and call it close enough.

## Decision

`sim/backend.py` reimplements `framebuf`'s MONO_HLSB bit packing, clipping and
glyph fallback, and `sim/font8x8.py` is transcribed from MicroPython's own
`extmod/font_petme128_8x8.h` (`just font` regenerates it). Same glyphs, same
metrics, same packing.

This is only possible because of the layering: `badger/canvas.py` and
`badger/screens/*` touch no hardware module, so the sim imports the *same code*
the badge runs rather than a parallel implementation.

## Consequences

- A PNG from `just sim` matches the panel pixel for pixel.
- The flip side: the sim never runs `badger/display.py`, so a bug in how the
  frame reaches the glass is invisible to it. That is how a 6-row offset (see
  `hardware/pinout.md`, "Panel geometry") shipped while every PNG looked right.
  If the badge and the sim disagree, suspect `display.py` first.
- Screens may never import `badger.display`, `machine`, `framebuf` or
  `network`. `just check` catches a violation because the render would fail
  under CPython.
- The sim has zero third-party dependencies — `just sim` works on a stock
  python3, including the PNG writer (`sim/png.py`).
