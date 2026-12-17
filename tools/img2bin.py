#!/usr/bin/env python3
"""Convert an image to a 1-bit PBM sized for the badge.

    python3 tools/img2bin.py logo.png --width 100
    python3 tools/img2bin.py photo.jpg --width 120 --dither

Do this on the host, not the badge: decoding a PNG on a microcontroller costs
flash, RAM and seconds, to produce an image that never changes.

Needs: pip install pillow
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pbm  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source")
    parser.add_argument("--out", help="default: alongside the source, as .pbm in assets/")
    parser.add_argument("--width", type=int, default=0, help="resize to this width, keeping aspect")
    parser.add_argument("--height", type=int, default=0)
    parser.add_argument("--dither", action="store_true",
                        help="Floyd-Steinberg; good for photos, bad for logos and text")
    parser.add_argument("--threshold", type=int, default=128, help="cutoff when not dithering")
    parser.add_argument("--invert", action="store_true")
    args = parser.parse_args(argv)

    try:
        from PIL import Image
    except ImportError:
        sys.exit("error: pillow not installed. Run: pip install pillow   (or: just deps-host)")

    image = Image.open(args.source).convert("L")
    if args.width or args.height:
        w, h = image.size
        if args.width and not args.height:
            target = (args.width, max(1, round(h * args.width / w)))
        elif args.height and not args.width:
            target = (max(1, round(w * args.height / h)), args.height)
        else:
            target = (args.width, args.height)
        image = image.resize(target, Image.LANCZOS)

    if args.dither:
        image = image.convert("1")  # Pillow dithers by default here
    else:
        image = image.point(lambda v: 255 if v >= args.threshold else 0, mode="1")

    width, height = image.size
    pixels = image.load()
    # Pillow mode "1": 0 is black. PBM: 1 is black.
    def is_ink(x, y):
        dark = pixels[x, y] == 0
        return not dark if args.invert else dark

    out = args.out
    if not out:
        stem = os.path.splitext(os.path.basename(args.source))[0]
        out = os.path.join("firmware", "badger", "assets", stem + ".pbm")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    size = pbm.write(out, width, height, is_ink)
    print("%s: %dx%d px, %d bytes" % (out, width, height, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
