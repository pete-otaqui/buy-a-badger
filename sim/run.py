#!/usr/bin/env python3
"""Render badge screens on your laptop, with no Pico attached.

    python3 sim/run.py                      # every screen -> out/*.png
    python3 sim/run.py identity --ascii     # one screen, straight to the terminal
    python3 sim/run.py identity --set name="Ada Lovelace" --scale 6

This imports badger.canvas and badger.screens but never badger.display, so if
a screen ever reaches for hardware the sim is where you find out.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "firmware"))
sys.path.insert(0, HERE)

import backend  # noqa: E402
import png  # noqa: E402
from badger import config as badger_config  # noqa: E402
from badger import screens as badger_screens  # noqa: E402
from badger.canvas import Canvas  # noqa: E402
from badger.context import Context  # noqa: E402

WIDTH, HEIGHT = 250, 122

# Stands in for a real person when rendering firmware/ itself.
SAMPLE = {
    "name": "Ada Lovelace",
    "handle": "@ada",
    "about": "Wrote the first published computer program, for a machine that was never built. "
             "Saw that it could compose music, not just do sums.",
    "joke": "What do reindeer hang on the tree? Horn-aments.",
    "stats": {
        "title": "last 12 months",
        "value": "1815",
        "label": "contributions",
        "rows": [["repos", "12"], ["streak", "36d"], ["best day", "10"], ["lang", "Ada"]],
        "activity": "0121012210" * 26,
    },
}


class FakeState:
    def __init__(self, data):
        self._data = data

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value

    def save(self, force=False):
        return False


def build_canvas():
    fb = backend.new_buffer(WIDTH, HEIGHT)
    return fb, Canvas(fb, WIDTH, HEIGHT, backend.new_buffer)


def coerce(raw):
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def to_ascii(fb, cols=125):
    """Half-width preview: two horizontal pixels per character cell."""
    step = max(1, WIDTH // cols)
    out = []
    for y in range(0, HEIGHT, step * 2):
        row = []
        for x in range(0, WIDTH, step):
            top = fb.pixel(x, y) == 0
            bottom = fb.pixel(x, min(y + step, HEIGHT - 1)) == 0
            row.append("█" if top and bottom else "▀" if top else "▄" if bottom else " ")
        out.append("".join(row))
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("screens", nargs="*", help="screen names (default: all)")
    parser.add_argument("--out", default=os.path.join(ROOT, "out"))
    parser.add_argument("--scale", type=int, default=4)
    parser.add_argument("--ascii", action="store_true", help="print to the terminal instead")
    parser.add_argument("--firmware", default=os.path.join(ROOT, "firmware"),
                        help="directory to take config.json and assets from, e.g. build/octocat")
    parser.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                        help="override a config key for this render")
    parser.add_argument("--battery", type=float, default=3.92)
    args = parser.parse_args(argv)

    config_path = os.path.join(args.firmware, "config.json")
    cfg = badger_config.load(config_path)
    if not os.path.exists(config_path):
        cfg.update(SAMPLE)  # bare firmware/ has no wearer
    for override in args.set:
        if "=" not in override:
            parser.error("--set expects KEY=VALUE, got %r" % override)
        key, _, value = override.partition("=")
        cfg[key] = coerce(value)

    wanted = args.screens or badger_screens.names(cfg)
    # Resolve the output directory before chdir, so a relative --out means what
    # the caller meant rather than something inside firmware/.
    out_dir = os.path.abspath(args.out)
    os.chdir(args.firmware)  # so screens can open relative assets
    if not args.ascii:
        os.makedirs(out_dir, exist_ok=True)

    ctx = Context(
        config=cfg,
        state=FakeState({"screen": 0, "boots": 42}),
        battery=args.battery,
        simulated=True,
    )

    failures = 0
    for name in wanted:
        fb, canvas = build_canvas()
        try:
            screen = badger_screens.load(name)
            screen.render(canvas, ctx)
        except Exception as exc:  # a broken screen should not stop the others
            failures += 1
            print("%-10s FAILED: %s: %s" % (name, type(exc).__name__, exc), file=sys.stderr)
            continue
        if args.ascii:
            print("\n== %s ==" % name)
            print(to_ascii(fb))
        else:
            path = os.path.join(out_dir, name + ".png")
            png.write_gray(path, fb.pixel, WIDTH, HEIGHT, args.scale)
            shown = os.path.relpath(path, ROOT)
            print("%-10s -> %s" % (name, path if shown.startswith("..") else shown))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
