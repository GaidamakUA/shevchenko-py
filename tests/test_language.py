"""Ports of upstream letter-case.test.ts, linguistics.test.ts, alphabet.test.ts."""

from shevchenko._language import (
    ALPHABET_ENCODING,
    copy_letter_case,
    is_monosyllable,
)


def test_copy_letter_case():
    assert copy_letter_case("Шевченко", "шевченкові") == "Шевченкові"
    assert copy_letter_case("ШЕВЧЕНКО", "шевченкові") == "ШЕВЧЕНКОВІ"
    assert copy_letter_case("шевченко", "ШЕВЧЕНКОВІ") == "шевченкові"


def test_is_monosyllable():
    assert is_monosyllable("Драй") is True
    assert is_monosyllable("Хмара") is False


def test_alphabet_encoding():
    assert ALPHABET_ENCODING["а"] == 1
    assert ALPHABET_ENCODING["я"] == 33
    assert len(ALPHABET_ENCODING) == 33
