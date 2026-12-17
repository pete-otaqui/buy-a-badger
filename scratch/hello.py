"""Smallest possible proof of life: text on the panel, nothing else.

Run with:  mpremote mount firmware run scratch/hello.py
`mount` exposes firmware/ to the board over USB, so the driver import works
with nothing copied to the Pico's flash.
"""

from badger.drivers.epd_2in13_v4 import EPD_2in13_V4_Landscape

epd = EPD_2in13_V4_Landscape()   # resets the panel and inits it
epd.fill(0xFF)                   # 0xFF = white
epd.text("HELLO", 10, 10, 0x00)  # 0x00 = black
epd.text("buy-a-badger", 10, 30, 0x00)
epd.display(epd.buffer)          # ~2s full refresh
epd.sleep()                      # image stays on glass with no power
print("done - look at the panel")
