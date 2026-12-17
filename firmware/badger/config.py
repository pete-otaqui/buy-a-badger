"""Badge configuration: shared settings here, the wearer's details in JSON.

DEFAULTS is the same on every badge. config.json holds only what differs per
person; tools/provision.py generates it from a GitHub username, so it exists on
the badge and in build/, never in firmware/.
"""

import json

DEFAULTS = {
    "name": "Your Name",
    "org": "REGPASS.AI",
    "event": "XMAS Party",
    "url": "https://github.com/pete-otaqui/buy-a-badger",  # run `just qr` after changing
    "screens": ["identity", "qr", "emoji", "stats", "about", "joke", "status"],
    "rotate_s": 10,            # seconds per screen; 0 holds the first screen
    "screen_s": {"about": 20, "joke": 20},  # screens that need longer than rotate_s
    "refresh": {
        "full_every": 10,      # force a full refresh after N partial ones
        "use_fast_init": True, # init_fast() trades a little contrast for speed
    },
}


def _merge(base, extra):
    out = dict(base)
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def _read(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except OSError:
        return {}
    except ValueError as exc:
        # A damaged config.json should be loud, not a silently default badge.
        raise ValueError("%s is not valid JSON: %s" % (path, exc))


def load(path="config.json"):
    return _merge(DEFAULTS, _read(path))
