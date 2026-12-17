# buy-a-badger

A smart conference badge: **Raspberry Pi Pico W** + **Waveshare 2.13"
e-Paper Module for Pico** (SKU 19406, 250×122 black and white).

E-paper holds its image with no power at all, so your name stays on the badge
even when it is switched off or the battery runs flat.

There are **no buttons**. The badge shows each screen in turn, changing every
`rotate_s` seconds.

## Getting started

### 1. Install the tools (once)

```sh
brew install just          # task runner: `just <thing>` runs the recipes in justfile
pip install mpremote       # talks to the Pico over USB
brew install gh            # reads GitHub profiles
gh auth login
```

You also need `python3`.

### 2. Put MicroPython on the Pico (once per Pico)

1. Download the `.uf2` for the **Pico W** (not the Pico 2 W) from
   <https://micropython.org/download/RPI_PICO_W/>. Version 1.28.0 is known to
   install and run; use the same one for every badge.
2. Hold the **BOOTSEL** button on the Pico while you plug it into USB.
3. A drive called `RPI-RP2` appears. Drag the `.uf2` onto it. The Pico restarts
   by itself.

### 3. Check the screen works

With the Pico plugged into the e-paper module:

```sh
mpremote mount firmware run scratch/hello.py
```

After a couple of seconds the panel should say **HELLO**. If it does, the
hardware is fine.

### 4. Make a badge

The only thing you supply is a GitHub username:

```sh
just badge octocat        # preview only → out/octocat/*.png
just provision octocat    # build, preview, install
```

**`just provision` wipes the connected Pico first**, so nothing from an earlier
owner is left behind. It stops if it finds no Pico, or more than one.

The preview is pixel-exact: what you see in `out/octocat/*.png` is what the
badge shows.

- Name, handle and stats all come from the GitHub profile. To change
  them, change the profile and provision again.
- The about text is written by [Claude Code](https://claude.com/claude-code)
  from public profile data, if `claude` is installed and logged in on your
  laptop. If not, or if they have few public repos, it says so and uses their
  GitHub bio. No bio either: no about screen.
- The joke is picked at random from `tools/jokes.txt`, one joke per line. No two
  badges get the same one until they run out.
- **Read both before you install.** They are saved in
  `build/<username>.about.txt` and `.joke.txt`, so what you previewed is what
  gets installed. Edit a file to change the text, or delete it for a new one.
- The font is ASCII only: `José` becomes `Jose`. A name with no ASCII form
  falls back to the username, with a warning.
- Repo count and language use public repos only. Private contributions are
  included only if that person shows them on their GitHub profile.

## Settings

These are the same on every badge. They live in `DEFAULTS` in
`firmware/badger/config.py`:

| Key | What it does |
|-----|--------------|
| `org`, `event` | the text at the top left and bottom right of the name screen |
| `url` | where the QR code goes: this repo. After changing it, run `just deps-host` once, then `just qr` |
| `screens` | which screens to show, in order: `identity`, `qr`, `emoji`, `stats`, `about`, `joke`, `status` |
| `emojis` | which emojis the `emoji` screen shows, in order (default: all). Names are in `badger/screens/emoji.py` |
| `rotate_s` | seconds per screen. `0` keeps the first screen up for good |
| `screen_s` | longer (or shorter) times for particular screens, such as 20 for `about` and `joke` |
| `refresh.full_every` | a full (flashing) refresh every N changes, to clear ghosting |
| `refresh.use_fast_init` | faster, slightly lighter refresh. Set `False` if you see smudges |

Try a change on your laptop, with a made-up wearer:

```sh
just sim                                # every screen → out/*.png
just ascii identity                     # one screen, drawn in the terminal
just try 'name=Grace Brewster Hopper'   # see how a value fits
```

Then update a badge you have already made with `just push && just reset`. That
replaces the code and settings but keeps whose badge it is.

## When something goes wrong

| Symptom | Try |
|---------|-----|
| Badge shows **BADGE ERROR** | the message is the Python error. Fix it, then `just push && just reset` |
| You want to see printed output | `just repl`, then press Ctrl-D to restart and watch |
| Deleted a file locally but it still runs on the badge | `just provision <username>`, which wipes first. `push` only adds and overwrites |
| The badge looks different from `just sim` | the bug is almost certainly in `badger/display.py`, which the sim never runs |
| `mpremote` says "Device not configured" | the Pico was mid-restart. Wait a second and run it again |

## Layout

```
firmware/                 everything that lands on the Pico
├── main.py               start up → draw → change screens on a timer
└── badger/
    ├── config.py         settings shared by every badge
    ├── prose.py          the layout shared by the about and joke screens
    ├── canvas.py         drawing + text fitting — the only API screens use
    ├── display.py        the hardware half: owns the panel, hands out a Canvas
    ├── drivers/          Waveshare's panel driver, copied in unmodified
    ├── screens/          one file per screen, each with render(canvas, ctx)
    ├── power.py          battery reading
    └── state.py          a boot counter that survives restarts
scratch/hello.py          hardware check: one word on the panel
sim/                      laptop preview, no dependencies
tools/                    provisioning, QR and image conversion
build/<username>/         a finished badge: firmware/ + config.json (git-ignored)
hardware/                 pinout, parts list
docs/decisions/           why it is built this way
```

## How it fits together

```
GitHub username  →  tools/provision.py  →  config.json  (per person)
                                                 ↓
badger/config.py (shared settings)  ────────→  screens/*  →  Canvas  →  display.py  →  panel
                                                               ↑
                                         sim/ swaps in its own image, writes a PNG
```

`badger/canvas.py` and `badger/screens/*` import nothing hardware-specific, so
the simulator runs *the same code* the badge runs. `sim/backend.py` copies how
MicroPython's `framebuf` stores pixels, and `sim/font8x8.py` is MicroPython's
own font, so the PNGs match the panel.

### Rules worth keeping

- **Screens never touch hardware.** No `machine`, `framebuf`, `network` or
  `badger.display` imports. `just check` catches a violation, because the
  render fails on your laptop.
- **The Waveshare driver stays unmodified.** Fixes go in `display.py`, so
  `just vendor` can re-download it cleanly.
- **Images are converted on the laptop.** `just qr` and `just img` do it, so
  the badge never decodes images.
- **No personal data in `firmware/`.** It comes from GitHub when a badge is
  made, and lives only in `build/` and on that badge.

## Adding a screen

```python
# firmware/badger/screens/now_playing.py
from badger.canvas import INK, PAPER

TITLE = "Now playing"

def render(canvas, ctx):
    canvas.clear(PAPER)
    canvas.text_center("Now playing", 8, 1)
    scale, lines = canvas.fit_block(ctx.get("track"), canvas.width - 8, 60)
    for i, line in enumerate(lines):
        canvas.text_center(line, 30 + i * canvas.text_height(scale), scale)
```

Register it in `badger/screens/__init__.py`. Add it to `screens` in
`badger/config.py`, plus a `"track"` value (or, if it differs per person, set it
in `build_config` in `tools/provision.py`). Then run `just sim now_playing`.

## Refreshing the screen

| Call | What it does |
|------|--------------|
| `display.show()` | full refresh: clean, about 2s, visibly flashes |
| `display.show(partial=True)` | fast update, no flash, needs a baseline |
| `display.set_base()` | saves the baseline that partial updates compare against |

Screen changes use partial refreshes. Those slowly leave faint ghost images,
so `main.py` does a full refresh every `refresh.full_every` changes.

## Prior art

Pimoroni's [Badger 2040](https://shop.pimoroni.com/products/badger-2040) is
this project as a shipping product. Its `badger_os` launcher-and-apps structure
is worth reading before you add more screens.
