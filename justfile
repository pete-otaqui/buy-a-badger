# buy-a-badger -- task runner. `just --list` for the menu.

port := env_var_or_default("BADGER_PORT", "auto")
mp   := "mpremote connect " + port

# The sim imports firmware/ on the laptop; don't leave .pyc files for push to copy.
export PYTHONDONTWRITEBYTECODE := "1"

default:
    @just --list

# --- simulator (no hardware needed) ---------------------------------------

# Render every screen to out/*.png, with a made-up wearer
sim *screens:
    python3 sim/run.py {{screens}}

# Render a screen straight to the terminal
ascii screen="identity":
    python3 sim/run.py {{screen}} --ascii

# See how a value fits: just try 'name=Grace Brewster Hopper'
try setting:
    python3 sim/run.py identity --set "{{setting}}"

# Syntax-check everything and prove all screens still render
check:
    python3 -m compileall -q firmware sim tools
    python3 sim/run.py --out /tmp/badger-check
    python3 -c 'import sys; sys.path.insert(0, "tools"); import provision; print(len(provision.load_jokes()), "jokes fit")'
    @echo "ok: all screens render"

# --- assets ----------------------------------------------------------------

# Regenerate the QR code after changing "url" in badger/config.py
qr:
    python3 tools/make_qr.py

# Convert an image: just img logo.png
img source *args:
    python3 tools/img2bin.py "{{source}}" {{args}}

# Host-side tools, needed only for `just qr` and `just img`
deps-host:
    python3 -m pip install qrcode pillow

# --- one badge per person ---------------------------------------------------

# Build and preview a badge from GitHub: just badge octocat
badge username:
    @python3 tools/provision.py "{{username}}"

# Same, then WIPE the connected Pico and install it
provision username:
    @python3 tools/provision.py --flash "{{username}}"

# --- device ----------------------------------------------------------------

# Update the code on a badge. Keeps whose badge it is.
push:
    find firmware -name __pycache__ -prune -exec rm -rf {} +
    {{mp}} cp -r firmware/. :
    @echo 'pushed. run "just reset" to start it.'

# Push and immediately watch it boot
run: push
    {{mp}} run firmware/main.py

reset:
    {{mp}} reset

repl:
    {{mp}} repl

ls:
    {{mp}} fs ls

# Wipe the device filesystem. push does not delete files you removed locally.
wipe:
    {{mp}} run tools/wipe.py

# --- maintenance -----------------------------------------------------------

# Re-fetch the Waveshare driver (see tools/vendor-driver.sh for variants)
vendor variant="2.13_V4":
    ./tools/vendor-driver.sh {{variant}}

# Regenerate sim/font8x8.py from MicroPython's font header
font:
    curl -sSL -o /tmp/font_petme128_8x8.h https://raw.githubusercontent.com/micropython/micropython/master/extmod/font_petme128_8x8.h
    python3 tools/font_h_to_py.py /tmp/font_petme128_8x8.h > sim/font8x8.py

clean:
    rm -rf out build __pycache__ */__pycache__ */*/__pycache__ */*/*/__pycache__
