#!/usr/bin/env python3
"""Generate a QR code as a 1-bit PBM for the badge to blit.

    python3 tools/make_qr.py                 # "url" from badger/config.py
    python3 tools/make_qr.py https://example.com --out other.pbm

Generated on the host, not the badge: a QR encoder in flash would be a lot of
code to redraw an image that changes approximately never.

Needs: pip install qrcode   (pure Python, no Pillow)
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pbm  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRMWARE = os.path.join(ROOT, "firmware")
sys.path.insert(0, FIRMWARE)
from badger.config import DEFAULTS  # noqa: E402


PANEL_H = 122


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", nargs="?", default=DEFAULTS["url"], help="URL or payload to encode")
    parser.add_argument("--out", default=os.path.join(FIRMWARE, "badger", "assets", "qr.pbm"))
    parser.add_argument("--target", type=int, default=PANEL_H - 8,
                        help="target size in pixels (default: fit the panel height)")
    parser.add_argument("--border", type=int, default=2, help="quiet zone, in modules")
    parser.add_argument("--error", default="M", choices=["L", "M", "Q", "H"])
    args = parser.parse_args(argv)

    try:
        import qrcode
    except ImportError:
        sys.exit("error: qrcode not installed. Run: pip install qrcode   (or: just deps-host)")

    levels = {
        "L": qrcode.constants.ERROR_CORRECT_L,
        "M": qrcode.constants.ERROR_CORRECT_M,
        "Q": qrcode.constants.ERROR_CORRECT_Q,
        "H": qrcode.constants.ERROR_CORRECT_H,
    }
    qr = qrcode.QRCode(error_correction=levels[args.error], border=args.border, box_size=1)
    qr.add_data(args.data)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    modules = len(matrix)

    # Integer scale only: a fractionally-scaled QR has uneven module edges and
    # scanners hate it. Round down so it always fits the target.
    scale = max(1, args.target // modules)
    size = modules * scale
    if size > args.target:
        sys.exit("error: %d modules will not fit in %dpx even at scale 1" % (modules, args.target))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    pbm.write(args.out, size, size, lambda x, y: matrix[y // scale][x // scale])
    print("%s: %d modules at scale %d -> %dx%d px" % (args.out, modules, scale, size, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
