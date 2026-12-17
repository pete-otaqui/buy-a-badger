"""A few lines about the wearer, written by tools/provision.py."""

from badger import prose

TITLE = "About"


def render(canvas, ctx):
    prose.render(canvas, "ABOUT", ctx.get("handle"), ctx.get("about"))
