# Third-party code

## Waveshare panel driver

`firmware/badger/drivers/epd_2in13_v4.py` is vendored unmodified from
[waveshareteam/Pico_ePaper_Code](https://github.com/waveshareteam/Pico_ePaper_Code),
`python/Pico_ePaper-2.13_V4.py`, pinned at commit
`03a81e9cb8a46601d1fb41ccd9d442a0fbf2e0ef`. Only the filename changed, because
`Pico_ePaper-2.13_V4.py` is not an importable Python module name. Waveshare
ships it under an MIT-style permissive notice; see the header of the file
itself. Re-fetch with `just vendor`.

## 8x8 font

`sim/font8x8.py` is transcribed from MicroPython's `extmod/font_petme128_8x8.h`
by `tools/font_h_to_py.py`. MicroPython is MIT licensed, © 2013–2023 Damien P.
George and contributors. It is used only by the simulator — on-device, the same
glyphs come from the firmware's own `framebuf`.
