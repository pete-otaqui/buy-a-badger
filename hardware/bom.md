# Bill of materials

| Item | Notes |
|------|-------|
| Raspberry Pi Pico W | The badge never uses the radio, so a plain Pico should work too (untested). It needs the `RPI_PICO` MicroPython build instead. |
| Waveshare 2.13" e-Paper Module for Pico (SKU 19406) | Part no. `Pico-ePaper-2.13`, 250×122 mono B/W, SPI. This repo vendors the **V4** driver, which is the current revision. |
| LiPo cell + charger/boost | E-paper holds its image at zero power, so runtime is dominated by how often the screen changes. |
| Lanyard / clip, case | `case/` is for your own STL or OpenSCAD source. |

## Panel revision

Nothing to check. Waveshare's wiki for this part says V4 "is completely
compatible with V3", and V4 is the current revision, so the vendored V4 driver
is the right one for any 19406 you are shipped.

The one V4-specific thing we use is `init_fast()` — the faster, slightly
lower-contrast init that `refresh.use_fast_init` in `firmware/badger/config.py` controls. Set
it to `false` if you ever see artefacts.

The `-B`, `-C` and `-D` suffixes in Waveshare's driver directory are *different
products* (tri-colour and flexible panels), not revisions of this one. You want
plain `2.13_V4`, which is the default:

    just vendor

Source: <https://www.waveshare.com/wiki/Pico-ePaper-2.13>
