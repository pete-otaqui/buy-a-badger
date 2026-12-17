# 0001 — MicroPython, not C or Rust

**Status:** accepted

## Context

A badge is a visual design problem wearing a firmware costume. The work is
mostly "is my name big enough to read across a room", which takes a few dozen
iterations to get right. The panel refreshes in roughly two seconds and the
CPU is idle the rest of the time, so execution speed is nearly irrelevant.

## Decision

MicroPython, with a host-side simulator (`sim/`) as the primary design surface.

## Consequences

- Layout iteration is a sub-second `just sim`, with no flash cycle and no
  hardware attached.
- Config is data on the filesystem, so changing your name is a file copy.
- We give up fine control over deep-sleep current. If battery life turns out to
  matter more than expected, the port target is `badger/canvas.py` plus the
  screens — they are deliberately free of `machine` and `framebuf` imports.
- Pure-Python drawing is slow enough that `invert_rect` over the full panel is
  noticeable. Prefer `bar()` plus reversed-out text.
