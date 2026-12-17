"""Tiny persisted state that survives a reboot (currently just a boot count).

Written to flash, so keep writes rare -- flash wear is real and a badge that
saves on every screen change will outlive its filesystem by less than you think.
save() is therefore explicit and skips no-op writes.
"""

import json

PATH = "state.json"
DEFAULTS = {"screen": 0, "boots": 0}


class State:
    def __init__(self, path=PATH):
        self.path = path
        self._data = dict(DEFAULTS)
        self._dirty = False
        try:
            with open(path) as fh:
                loaded = json.load(fh)
            if isinstance(loaded, dict):
                self._data.update(loaded)
        except (OSError, ValueError):
            pass  # first boot, or corrupt file -- defaults are fine

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        if self._data.get(key) != value:
            self._data[key] = value
            self._dirty = True

    def save(self, force=False):
        if not (self._dirty or force):
            return False
        with open(self.path, "w") as fh:
            json.dump(self._data, fh)
        self._dirty = False
        return True
