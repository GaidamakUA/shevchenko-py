"""Inverse declension: corpus-driven accuracy floors and API behavior.

The corpus assertions are aggregate thresholds, not per-item, because inverse
declension is legitimately ambiguous: distinct nominatives can share an
oblique form. The hard guarantee tested here is recall — the true nominative
is always the answer or among the alternatives.
"""

import json
from pathlib import Path

import pytest

import shevchenko
from shevchenko import to_nominative

NAMES = json.loads(
    (Path(__file__).parent / "data" / "anthroponyms.json").read_text(encoding="utf-8")
)
MILITARY = json.loads(
    (Path(__file__).parent / "data" / "military.json").read_text(encoding="utf-8")
)
FIELDS = {
    "given_name": "givenName",
    "patronymic_name": "patronymicName",
    "family_name": "familyName",
}
SWEEP_CASES = [case for case in shevchenko.CASES[1:] if case != "vocative"]


def test_names_corpus_recall_and_accuracy():
    stats = {field: {"top1": 0, "recall": 0, "total": 0} for field in FIELDS}
    for item in NAMES:
        nominative = item["grammaticalCases"]["nominative"]
        for case in SWEEP_CASES:
            observed_forms = item["grammaticalCases"][case]
            observed = {
                field: observed_forms[key]
                for field, key in FIELDS.items()
                if observed_forms.get(key)
            }
            if not observed:
                continue
            result = to_nominative(observed, gender=item["gender"])
            for field in observed:
                truth = nominative[FIELDS[field]]
                stats[field]["total"] += 1
                if result[field] == truth:
                    stats[field]["top1"] += 1
                elif truth in result.get("alternatives", {}).get(field, []):
                    stats[field]["recall"] += 1

    for field, s in stats.items():
        # The design guarantee: the truth is never lost.
        assert s["top1"] + s["recall"] == s["total"], field
    assert stats["patronymic_name"]["top1"] == stats["patronymic_name"]["total"]
    assert stats["given_name"]["top1"] / stats["given_name"]["total"] >= 0.94
    assert stats["family_name"]["top1"] / stats["family_name"]["total"] >= 0.74


def test_military_ranks_invert_exactly():
    for item in MILITARY["ranks"]:
        for case in SWEEP_CASES:
            result = to_nominative(military_rank=item[case])
            assert result["military_rank"] == item["nominative"], (
                f"{item[case]} ({case})"
            )


def test_military_appointments_thresholds():
    top1 = recall = total = 0
    for item in MILITARY["appointments"][::5]:
        for case in SWEEP_CASES:
            result = to_nominative(military_appointment=item[case])
            total += 1
            if result["military_appointment"] == item["nominative"]:
                top1 += 1
            elif item["nominative"] in result.get("alternatives", {}).get(
                "military_appointment", []
            ):
                recall += 1
    assert top1 / total >= 0.95
    assert (top1 + recall) / total >= 0.98


def test_round_trip_property():
    # The user-facing contract: case -> nominative -> case reproduces input.
    for gender, given, family in [
        ("masculine", "Тарас", "Шевченко"),
        ("feminine", "Оксана", "Балабуха"),
        ("masculine", "Батіг", None),
    ]:
        for case in SWEEP_CASES:
            declined = shevchenko.in_case(
                case, gender=gender, given_name=given, family_name=family
            )
            recovered = to_nominative(declined, case=case, gender=gender)
            redeclined = shevchenko.in_case(
                case,
                gender=gender,
                given_name=recovered.get("given_name"),
                family_name=recovered.get("family_name"),
            )
            assert redeclined == declined


def test_joint_case_resolution_disambiguates():
    result = to_nominative(given_name="Оксані", patronymic_name="Любомирівні")
    assert result["given_name"] == "Оксана"
    assert result["patronymic_name"] == "Любомирівна"
    assert result["gender"] == "feminine"


def test_mixed_case_input():
    # Surname already nominative, the rest genitive: each field resolves.
    result = to_nominative(
        family_name="Іванов", given_name="Івана", patronymic_name="Івановича"
    )
    assert result["family_name"] == "Іванов"
    assert result["given_name"] == "Іван"
    assert result["patronymic_name"] == "Іванович"


def test_three_way_mixed_case_input():
    # Ablative + nominative + genitive in one input: per-field fallback.
    result = to_nominative(
        family_name="Івановим", given_name="Іван", patronymic_name="Івановича"
    )
    assert result["family_name"] == "Іванов"
    assert result["given_name"] == "Іван"
    assert result["patronymic_name"] == "Іванович"


def test_mixed_case_fixed_point_field_still_inverts():
    # "Любомирівну" matches no forward rule (a fixed point), so its identity
    # reading vacuously explains any case; the active inversion must win even
    # though the fields are in different cases (dative + accusative).
    result = to_nominative(given_name="Оксані", patronymic_name="Любомирівну")
    assert result["given_name"] == "Оксана"
    assert result["patronymic_name"] == "Любомирівна"


def test_nominative_input_is_stable():
    result = to_nominative(
        given_name="Тарас", family_name="Шевченко", gender="masculine"
    )
    assert result["given_name"] == "Тарас"
    assert result["family_name"] == "Шевченко"


def test_military_head_and_attributes():
    result = to_nominative(military_appointment="заступника командира взводу")
    assert result["military_appointment"] == "заступник командира взводу"
    result = to_nominative(military_rank="старшого солдата")
    assert result["military_rank"] == "старший солдат"


def test_letter_case_preserved():
    result = to_nominative(family_name="ШЕВЧЕНКА", gender="masculine")
    assert result["family_name"] == "ШЕВЧЕНКО"


def test_vocative_requires_explicit_case():
    default = to_nominative(given_name="Тарасе", gender="masculine")
    explicit = to_nominative(given_name="Тарасе", gender="masculine", case="vocative")
    assert explicit["given_name"] == "Тарас"
    assert default["given_name"] == "Тарасе"  # vocative not in default sweep


def test_validation_errors():
    with pytest.raises(shevchenko.InputValidationError):
        to_nominative(given_name="Івана", case="ablativ")
    with pytest.raises(shevchenko.InputValidationError):
        to_nominative(family_name="Романа")  # gender unresolvable
    with pytest.raises(shevchenko.InputValidationError):
        to_nominative(givenName="Івана")