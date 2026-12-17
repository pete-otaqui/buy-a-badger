"""What a screen is handed at render time.

Screens get this instead of reaching for globals, which is what keeps them
runnable under sim/ with no hardware present. Anything hardware-backed is
optional and may be None -- screens must cope.
"""


class Context:
    def __init__(self, config, state=None, battery=None, simulated=False):
        self.config = config
        self.state = state
        self.battery = battery      # volts, or None if unavailable
        self.simulated = simulated

    def get(self, key, default=""):
        """Shorthand for top-level config lookups: ctx.get('name')."""
        value = self.config.get(key, default)
        return default if value is None else value
