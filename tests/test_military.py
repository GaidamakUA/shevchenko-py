"""Full upstream military corpus: ranks and appointments in all 7 cases."""

import json
from pathlib import Path

import pytest

import shevchenko

CORPUS = json.loads(
    (Path(__file__).parent / "data" / "military.json").read_text(encoding="utf-8")
)

# Upstream ext test data expects hard-stem "Токара", but the current shevchenko
# core (verified against the live JS library) declines soft-stem "Токаря".
_STALE_UPSTREAM_ENTRIES = {"Токар", "Старший токар"}


@pytest.mark.parametrize("item", CORPUS["ranks"], ids=lambda item: item["nominative"])
def test_rank(item):
    errors = []
    for case, expected in item.items():
        actual = shevchenko.in_case(case, military_rank=item["nominative"])[
            "military_rank"
        ]
        if actual != expected:
            errors.append(f"{case}: {actual!r} != {expected!r}")
    assert not errors, "; ".join(errors)


@pytest.mark.parametrize(
    "item", CORPUS["appointments"], ids=lambda item: item["nominative"][:60]
)
def test_appointment(item):
    if item["nominative"] in _STALE_UPSTREAM_ENTRIES:
        pytest.skip("stale expected data upstream; live JS library matches our output")
    errors = []
    for case, expected in item.items():
        actual = shevchenko.in_case(case, military_appointment=item["nominative"])[
            "military_appointment"
        ]
        if actual != expected:
            errors.append(f"{case}: {actual!r} != {expected!r}")
    assert not errors, "; ".join(errors)
