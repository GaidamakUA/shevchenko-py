"""shevchenko — Ukrainian declension of names, military ranks, and appointments.

A minimal, dependency-free Python port of shevchenko-js and its military
extension (https://github.com/tooleks/shevchenko-js, MIT).

    >>> import shevchenko
    >>> shevchenko.in_genitive(
    ...     gender="masculine",
    ...     given_name="Тарас",
    ...     patronymic_name="Григорович",
    ...     family_name="Шевченко",
    ...     military_rank="старший солдат",
    ... )
    {'given_name': 'Тараса', 'patronymic_name': 'Григоровича',
     'family_name': 'Шевченка', 'military_rank': 'старшого солдата'}

When ``gender`` is omitted it is auto-detected from the patronymic or given
name; an undetectable gender raises :class:`InputValidationError`.
"""

import unicodedata

from . import _gender, _military, _names
from ._language import (  # noqa: F401  (re-exported constants)
    ABLATIVE,
    ACCUSATIVE,
    CASES,
    DATIVE,
    FEMININE,
    GENDERS,
    GENITIVE,
    LOCATIVE,
    MASCULINE,
    NOMINATIVE,
    VOCATIVE,
)

__all__ = [
    "InputValidationError",
    "detect_gender",
    "in_case",
    "in_nominative",
    "in_genitive",
    "in_dative",
    "in_accusative",
    "in_ablative",
    "in_locative",
    "in_vocative",
    "CASES",
    "GENDERS",
    "MASCULINE",
    "FEMININE",
    "NOMINATIVE",
    "GENITIVE",
    "DATIVE",
    "ACCUSATIVE",
    "ABLATIVE",
    "LOCATIVE",
    "VOCATIVE",
]

__version__ = "0.1.0"


class InputValidationError(ValueError):
    pass


_NAME_FIELDS = ("given_name", "patronymic_name", "family_name")
_FIELDS = _NAME_FIELDS + ("military_rank", "military_appointment")

_INFLECTORS = {
    "given_name": _names.inflect_given_name,
    "patronymic_name": _names.inflect_patronymic_name,
    "family_name": _names.inflect_family_name,
}


def _normalize_input(source, kwargs, allowed_fields):
    merged = {**(source or {}), **kwargs}
    unknown = set(merged) - set(allowed_fields) - {"gender"}
    if unknown:
        raise InputValidationError(f"Unknown parameters: {sorted(unknown)}.")
    normalized = {}
    for field in allowed_fields:
        value = merged.get(field)
        if value is None:
            continue
        if not isinstance(value, str):
            raise InputValidationError(f'The "{field}" parameter must be a string.')
        normalized[field] = unicodedata.normalize("NFC", value)
    if not normalized:
        raise InputValidationError(
            f"At least one of the following parameters must present: {allowed_fields}."
        )
    return merged.get("gender"), normalized


def _resolve_gender(gender, fields):
    if gender in GENDERS:
        return gender
    if gender is not None:
        raise InputValidationError(
            f'The "gender" parameter must be one of {GENDERS}, got {gender!r}.'
        )
    detected = _gender.detect_gender(
        given_name=fields.get("given_name"),
        patronymic_name=fields.get("patronymic_name"),
    )
    if detected is None:
        raise InputValidationError(
            'The grammatical gender could not be detected; pass gender="masculine"'
            ' or gender="feminine" explicitly.'
        )
    return detected


def in_case(case, input=None, **kwargs):
    """Inflect the given fields in ``case`` and return them as a dict.

    Fields: given_name, patronymic_name, family_name, military_rank,
    military_appointment. ``gender`` applies to the name fields and is
    auto-detected when omitted.
    """
    if case not in CASES:
        raise InputValidationError(f'The "case" parameter must be one of {CASES}.')
    gender, fields = _normalize_input(input, kwargs, _FIELDS)
    if any(field in fields for field in _NAME_FIELDS):
        gender = _resolve_gender(gender, fields)

    result = {}
    for field, value in fields.items():
        if field in _INFLECTORS:
            result[field] = _INFLECTORS[field](value, gender, case)
        elif field == "military_rank":
            result[field] = _military.inflect_military(value, case, _military.RANK)
        else:
            result[field] = _military.inflect_military(
                value, case, _military.APPOINTMENT
            )
    return result


def in_nominative(input=None, **kwargs):
    return in_case(NOMINATIVE, input, **kwargs)


def in_genitive(input=None, **kwargs):
    return in_case(GENITIVE, input, **kwargs)


def in_dative(input=None, **kwargs):
    return in_case(DATIVE, input, **kwargs)


def in_accusative(input=None, **kwargs):
    return in_case(ACCUSATIVE, input, **kwargs)


def in_ablative(input=None, **kwargs):
    return in_case(ABLATIVE, input, **kwargs)


def in_locative(input=None, **kwargs):
    return in_case(LOCATIVE, input, **kwargs)


def in_vocative(input=None, **kwargs):
    return in_case(VOCATIVE, input, **kwargs)


def detect_gender(input=None, **kwargs):
    """Return "masculine"/"feminine" from the patronymic or given name, else None."""
    _, fields = _normalize_input(input, kwargs, _NAME_FIELDS)
    return _gender.detect_gender(
        given_name=fields.get("given_name"),
        patronymic_name=fields.get("patronymic_name"),
    )
