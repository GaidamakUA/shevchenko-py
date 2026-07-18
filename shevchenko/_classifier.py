"""Family-name word-class classifier.

Pure-Python inference for the tiny upstream tfjs model
(Embedding 34x16 -> SimpleRNN 16, relu -> Dense 1, sigmoid), preceded by the
upstream cache of known-hard family names.
"""

import json
import math
import struct
from functools import lru_cache
from importlib import resources

from ._language import ADJECTIVE, ALPHABET_ENCODING, NOUN

_INPUT_SIZE = 20
_EMBED_DIM = 16
_UNITS = 16


@lru_cache(maxsize=1)
def _load_model():
    raw = resources.files(__package__).joinpath("data/classifier-weights.bin").read_bytes()
    values = struct.unpack(f"<{len(raw) // 4}f", raw)

    def take(count):
        nonlocal values
        chunk, values = values[:count], values[count:]
        return chunk

    def matrix(rows, cols):
        flat = take(rows * cols)
        return [flat[row * cols : (row + 1) * cols] for row in range(rows)]

    return {
        "embeddings": matrix(34, _EMBED_DIM),
        "kernel": matrix(_EMBED_DIM, _UNITS),
        "recurrent": matrix(_UNITS, _UNITS),
        "bias": take(_UNITS),
        "dense_kernel": matrix(_UNITS, 1),
        "dense_bias": take(1),
    }


@lru_cache(maxsize=1)
def _load_known_classes():
    data = resources.files(__package__).joinpath("data/family-name-classes.json")
    return json.loads(data.read_text(encoding="utf-8"))


def _encode(word, size=_INPUT_SIZE):
    letters = word[-size:].lower().rjust(size, "-")
    return [ALPHABET_ENCODING.get(letter, 0) for letter in letters]


def _decode(probability):
    return NOUN if probability >= 0.5 else ADJECTIVE


@lru_cache(maxsize=4096)
def classify_family_name(family_name):
    """Return the word class ("noun" or "adjective") of a family name."""
    known = _load_known_classes().get(family_name.lower())
    if known is not None:
        return known

    model = _load_model()
    state = [0.0] * _UNITS
    for index in _encode(family_name):
        embedded = model["embeddings"][index]
        state = [
            max(
                0.0,
                sum(embedded[i] * model["kernel"][i][unit] for i in range(_EMBED_DIM))
                + sum(state[i] * model["recurrent"][i][unit] for i in range(_UNITS))
                + model["bias"][unit],
            )
            for unit in range(_UNITS)
        ]
    logit = (
        sum(state[i] * model["dense_kernel"][i][0] for i in range(_UNITS))
        + model["dense_bias"][0]
    )
    probability = 1.0 / (1.0 + math.exp(-logit))
    return _decode(probability)
