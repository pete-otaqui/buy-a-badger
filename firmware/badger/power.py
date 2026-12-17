"""Battery and sleep.

E-paper's whole appeal for a badge is that the image costs nothing to hold, so
the power budget is: wake, draw, sleep the panel, sleep the MCU. The refresh
is the only thing that costs real current; the radio is never switched on.
"""

import time

# Pico VSYS sits behind a 3:1 divider on ADC3 / GP29.
_VSYS_ADC = 3
_DIVIDER = 3.0
_VREF = 3.3
_FULL_SCALE = 65535


def battery_volts():
    """Approximate VSYS in volts, or None if it cannot be read.

    CAVEAT, please verify against a multimeter before trusting it: GP29 is
    shared with the CYW43 radio chip on W boards, and the divider ratio has differed between Pico revisions. It is
    also VSYS, not the cell -- on USB power it reads ~5V, not your battery.
    """
    try:
        from machine import ADC, Pin
    except ImportError:
        return None
    try:
        Pin(29, Pin.IN)  # release GP29 from whatever last used it
        reading = ADC(_VSYS_ADC).read_u16()
    except (ValueError, OSError):
        return None
    return reading * _DIVIDER * _VREF / _FULL_SCALE


def on_usb():
    """True if VBUS is present. Pico W exposes this on WL_GPIO2."""
    try:
        from machine import Pin
    except ImportError:
        return None
    try:
        return bool(Pin("WL_GPIO2", Pin.IN).value())
    except (ValueError, TypeError, OSError):
        return None


def sleep_ms(ms):
    time.sleep_ms(ms) if hasattr(time, "sleep_ms") else time.sleep(ms / 1000)


def light_sleep(ms):
    """Halt the CPU but keep RAM and peripherals. Wakes on timer or IRQ."""
    try:
        import machine
    except ImportError:
        return sleep_ms(ms)
    machine.lightsleep(ms)


def deep_sleep(ms):
    """Lowest-power sleep. NOTE: this resets on wake, so main.py runs again.

    Anything you need across the boundary has to be in state.json, not RAM.
    Only a timer wakes it -- the badge has no buttons to wake it with.
    """
    try:
        import machine
    except ImportError:
        return sleep_ms(ms)
    machine.deepsleep(ms)
