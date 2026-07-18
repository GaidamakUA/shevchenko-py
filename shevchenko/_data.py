"""Package data access via plain file paths.

Deliberately avoids importlib.resources: its import chain (inspect, shutil,
tempfile, ...) costs ~25 ms, dwarfing this whole library. The trade-off is no
zipimport support, which this package does not need.
"""

import os

_DIR = os.path.join(os.path.dirname(__file__), "data")


def read_text(name):
    with open(os.path.join(_DIR, name), encoding="utf-8") as file:
        return file.read()


def read_bytes(name):
    with open(os.path.join(_DIR, name), "rb") as file:
        return file.read()
