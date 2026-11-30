"""Shared library for dataset repositories built to the PublicDataToolkit standard.

See STANDARD.md in https://github.com/AllenDowney/PublicDataToolkit.
"""

__version__ = "0.2.13"


def __getattr__(name):
    """`from pdt import load` (and LoadError), imported on first use so the CLI doesn't load pandas."""
    if name in ("load", "LoadError", "LoadResult", "LoadReport"):
        from . import loader as _load
        return getattr(_load, name)
    raise AttributeError(f"module 'pdt' has no attribute {name!r}")
