"""Full upstream anthroponym corpus: nominative input -> all 7 cases."""

import json
from pathlib import Path

import pytest

import shevchenko

CORPUS = json.loads(
    (Path(__file__).parent / "data" / "anthroponyms.json").read_text(encoding="utf-8")
)


def _label(item):
    nominative = item["grammaticalCases"]["nominative"]
    return " ".join(
        filter(None, (nominative.get("givenName"), nominative.get("familyName")))
    )


@pytest.mark.parametrize("item", CORPUS, ids=_label)
def test_anthroponym(item):
    nominative = item["grammaticalCases"]["nominative"]
    errors = []
    for case, expected in item["grammaticalCases"].items():
        result = shevchenko.in_case(
            case,
            gender=item["gender"],
            given_name=nominative.get("givenName"),
            patronymic_name=nominative.get("patronymicName"),
            family_name=nominative.get("familyName"),
        )
        actual = {
            "givenName": result.get("given_name"),
            "patronymicName": result.get("patronymic_name"),
            "familyName": result.get("family_name"),
        }
        for field, expected_value in expected.items():
            if actual[field] != expected_value:
                errors.append(f"{case}.{field}: {actual[field]!r} != {expected_value!r}")
    assert not errors, "; ".join(errors)
