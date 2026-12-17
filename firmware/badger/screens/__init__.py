"""Screen registry.

A screen is a module exposing `render(canvas, ctx)` and, optionally,
`TITLE`. Screens must import nothing hardware-specific --
only badger.canvas -- so that sim/run.py can render them on a laptop.

The order shown comes from "screens" in badger/config.py.
"""

REGISTRY = {
    "identity": "badger.screens.identity",
    "qr": "badger.screens.qr_card",
    "status": "badger.screens.status",
    "emoji": "badger.screens.emoji",
    "stats": "badger.screens.stats",
    "about": "badger.screens.about",
    "joke": "badger.screens.joke",
}

# Screens to leave out when the config key they show is empty.
NEEDS = {"about": "about", "joke": "joke"}


def load(name):
    """Import a screen module by registry name."""
    try:
        path = REGISTRY[name]
    except KeyError:
        raise ValueError("unknown screen %r (known: %s)" % (name, ", ".join(sorted(REGISTRY))))
    module = __import__(path)
    for part in path.split(".")[1:]:
        module = getattr(module, part)
    return module


def names(config=None):
    """Screen order from config, dropping anything unregistered or empty."""
    if not config:
        return list(REGISTRY)
    wanted = config.get("screens") or list(REGISTRY)
    return [n for n in wanted
            if n in REGISTRY and (n not in NEEDS or config.get(NEEDS[n]))] or list(REGISTRY)
