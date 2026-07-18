"""Ports of upstream word-transformer.test.ts and the decode half of
family-name-class-transformer.test.ts.

The upstream encode direction (word class -> training vector) and its
input-range errors belong to the JS training tooling, which this port does not
include.
"""

from shevchenko._classifier import _decode, _encode, classify_family_name

MIN_VAL = 1e-7


def test_encode_same_size_vector():
    assert _encode("шевченко", 8) == [29, 7, 3, 28, 7, 18, 15, 19]


def test_encode_larger_vector_pads_left():
    assert _encode("шевченко", 13) == [0, 0, 0, 0, 0, 29, 7, 3, 28, 7, 18, 15, 19]


def test_encode_smaller_vector_keeps_ending():
    assert _encode("шевченко", 3) == [18, 15, 19]


def test_encode_ignores_letter_case():
    assert _encode("шевченко", 8) == _encode("ШЕВЧЕНКО", 8)


def test_decode_threshold():
    assert _decode(0.5) == "noun"
    assert _decode(1.0) == "noun"
    assert _decode(0.0) == "adjective"
    assert _decode(0.5 - MIN_VAL) == "adjective"


def test_classify_known_cache_hit():
    # From the upstream incorrect-predictions cache.
    assert classify_family_name("Малих") == "adjective"
    assert classify_family_name("Штих") == "noun"


def test_classify_runs_model():
    # Not in the cache: exercises the pure-Python RNN inference path.
    assert classify_family_name("Задорожня") == "adjective"
    assert classify_family_name("Дубина") == "noun"
