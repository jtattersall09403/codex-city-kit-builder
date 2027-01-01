"""The review scenes by name, each built by its own file."""
import importlib

NAMES = ("hill", "deep", "pool", "knights", "seam")


def build(want=()):
    import site_  # noqa: F401
    return [importlib.import_module(n if n != "deep" else "under").build() for n in (want or NAMES)]
