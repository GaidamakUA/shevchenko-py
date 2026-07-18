"""Port of upstream detect-gender.test.ts, including the given-names corpus."""

import json
from pathlib import Path

import pytest

from shevchenko import detect_gender

GIVEN_NAMES_GENDERS = json.loads(
    (Path(__file__).parent / "data" / "given-names-genders.json").read_text(
        encoding="utf-8"
    )
)


def test_patronymic_name():
    assert detect_gender(patronymic_name="Григорович") == "masculine"
    assert detect_gender(patronymic_name="Петрівна") == "feminine"


@pytest.mark.parametrize(
    ("given_name", "gender"), GIVEN_NAMES_GENDERS.items(), ids=GIVEN_NAMES_GENDERS.keys()
)
def test_given_name(given_name, gender):
    assert detect_gender(given_name=given_name) == gender


def test_undetectable_returns_none():
    assert detect_gender(family_name="Шевченко") is None
    assert detect_gender(family_name="Косач") is None
