"""Badge entry point.

Boot sequence:
    config -> state -> display -> render
There are no buttons, so the badge cycles through its screens on a timer
(config "rotate_s"). With one screen, or rotate_s 0, it draws once and stops.

Two rules worth keeping:
  * Nothing here may be required for a screen to render. sim/run.py bypasses
    all of it, and that is the point.
  * Draw something even when things break. A badge showing a stack trace is a
    worse badge than one showing your name with a stale battery reading.
"""

from badger import config as badger_config
from badger import screens as badger_screens
from badger.context import Context
from badger.state import State


def draw(display, name, ctx, partial=False):
    screen = badger_screens.load(name)
    screen.render(display.canvas, ctx)
    if partial:
        display.show(partial=True)
    else:
        display.show()
        display.set_base()


def error_screen(display, message):
    """Last resort: say what broke, legibly, on the panel itself."""
    from badger.canvas import INK, PAPER

    canvas = display.canvas
    canvas.clear(PAPER)
    canvas.bar(0, 0, canvas.width, 16, INK)
    canvas.text("BADGE ERROR", 4, 4, 1, PAPER)
    y = 24
    for line in canvas.wrap(str(message), canvas.width - 8, 1)[:6]:
        canvas.text(line, 4, y, 1)
        y += 12
    display.show()


def main():
    cfg = badger_config.load()
    state = State()
    state.set("boots", (state.get("boots", 0) or 0) + 1)

    from badger.display import Display
    from badger import power

    display = Display(fast=(cfg.get("refresh") or {}).get("use_fast_init", True))

    try:
        order = badger_screens.names(cfg)
        index = 0
        state.set("screen", index)

        ctx = Context(
            config=cfg,
            state=state,
            battery=power.battery_volts(),
            simulated=False,
        )

        draw(display, order[index], ctx)
        state.save()

        rotate_s = cfg.get("rotate_s", 0) or 0
        if rotate_s <= 0 or len(order) < 2:
            return  # one screen: the image stays on glass at zero power

        screen_s = cfg.get("screen_s") or {}
        full_every = (cfg.get("refresh") or {}).get("full_every", 10)
        since_full = 0

        while True:
            power.sleep_ms(screen_s.get(order[index], rotate_s) * 1000)
            index = (index + 1) % len(order)
            ctx.battery = power.battery_volts()

            # Partial refreshes are fast but leave ghosting, so force a clean
            # full refresh every so often.
            since_full += 1
            use_partial = since_full < full_every
            if not use_partial:
                since_full = 0

            # Not saved: a write per rotation would wear the flash for nothing.
            state.set("screen", index)
            draw(display, order[index], ctx, partial=use_partial)

    except Exception as exc:  # noqa: BLE001 -- show it rather than die silently
        try:
            error_screen(display, "%s: %s" % (type(exc).__name__, exc))
        except Exception:
            pass
        raise
    finally:
        display.sleep()


if __name__ == "__main__":
    main()
