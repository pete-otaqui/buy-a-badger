# Pinout

## Panel — Waveshare 2.13" e-Paper Module for Pico (SKU WAV-19406)

The module is a carrier: the Pico plugs into it, so the header is consumed and
anything else you add has to be soldered to the pins the panel leaves alone.

Waveshare's published pinout, which matches the constants in the vendored
driver (`firmware/badger/drivers/epd_2in13_v4.py`) exactly:

| Signal | GPIO  | Notes                                  |
|--------|-------|----------------------------------------|
| VCC    | VSYS  | panel is powered from VSYS, not 3V3     |
| GND    | GND   |                                         |
| DIN    | GP11  | SPI1 MOSI                               |
| CLK    | GP10  | SPI1 SCK                                |
| CS     | GP9   | `CS_PIN`, low active                    |
| DC     | GP8   | `DC_PIN` (high: data, low: command)     |
| RST    | GP12  | `RST_PIN`, low active                   |
| BUSY   | GP13  | `BUSY_PIN`, input, pull-up              |

The driver opens `SPI(1)` at 4 MHz and relies on the default SPI1 pin mapping,
which is why CLK/DIN are not named as constants.

The module attaches directly to a Pico W.
Source: <https://www.waveshare.com/wiki/Pico-ePaper-2.13>

**Panel geometry.** 250 x 122 visible. The Landscape class allocates a
250 x 128 MONO_VLSB framebuffer because 122 is padded up to a byte boundary.
Its `display()` sends the rows bottom-up, so the padding lands at the *top*:
rows 0–5 are off-glass and the panel shows rows 6–127. `badger.display` gives
`Canvas` its own 250 x 122 frame and blits it 6 rows down before each refresh,
so screens draw from y=0 without knowing about the padding.

## Free pins

Everything except GP8–GP13 and the SPI1 defaults. The firmware uses none of
them.

This module has **no buttons**, and the firmware assumes none: screens rotate on
a timer (`rotate_s` in `firmware/badger/config.py`).

## Power

| Signal | Where | Notes |
|--------|-------|-------|
| VSYS   | ADC3 / GP29 | behind a 3:1 divider; see the caveats in `badger/power.py` |
| VBUS   | WL_GPIO2    | USB-present detect on W boards |

GP29 is shared with the CYW43 radio chip on W boards (this project never turns
the radio on). **Verify the divider ratio against a multimeter before trusting the
number** — it has differed between Pico revisions.
