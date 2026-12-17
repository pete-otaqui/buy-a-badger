#!/usr/bin/env bash
# Re-vendor the Waveshare panel driver.
#
# The driver is committed to the repo (firmware/badger/drivers/) rather than
# fetched at build time so the badge builds offline and the exact bytes on the
# panel are reviewable in git history. Only the *filename* is changed --
# "Pico_ePaper-2.13_V4.py" is not an importable module name.
#
# Usage: tools/vendor-driver.sh [variant]
#   variant defaults to 2.13_V4, the current revision of SKU 19406. Waveshare
#   state that V4 is completely compatible with V3, so there is no revision to
#   check before using it. The -B/-C/-D suffixes are different products
#   (tri-colour and flexible panels), not revisions of this one.
set -euo pipefail

VARIANT="${1:-2.13_V4}"
REPO="https://raw.githubusercontent.com/waveshareteam/Pico_ePaper_Code"
REF="${WAVESHARE_REF:-03a81e9cb8a46601d1fb41ccd9d442a0fbf2e0ef}"
DEST="firmware/badger/drivers/epd_2in13_v4.py"

URL="$REPO/$REF/python/Pico_ePaper-$VARIANT.py"
echo "fetching $URL"
curl -sSfL -o "$DEST" "$URL"
echo "wrote $DEST ($(wc -l < "$DEST" | tr -d ' ') lines)"
