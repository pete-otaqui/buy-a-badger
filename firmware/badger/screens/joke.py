"""A Christmas joke, picked from tools/jokes.txt by tools/provision.py."""

from badger import prose

TITLE = "Joke"


def render(canvas, ctx):
    prose.render(canvas, "XMAS JOKE", "HO HO HO", ctx.get("joke"))
