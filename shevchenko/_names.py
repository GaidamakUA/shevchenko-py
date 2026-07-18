"""Inflection of given names, patronymics, and family names."""

import re

from ._classifier import classify_family_name
from ._inflector import inflect_word
from ._language import FEMININE, MASCULINE, is_monosyllable

# Endings for which a family name may be either a noun or an adjective, so the
# classifier must disambiguate before rules are applied.
_UNCERTAIN_FEMININE = re.compile("[ая]$", re.IGNORECASE)
_UNCERTAIN_MASCULINE = re.compile("(ой|ий|ій|их)$", re.IGNORECASE)


def _inflect_parts(name, inflect_part):
    parts = name.split("-")
    last_index = len(parts) - 1
    return "-".join(
        inflect_part(part, index == last_index) for index, part in enumerate(parts)
    )


def inflect_given_name(name, gender, case):
    return _inflect_parts(
        name,
        lambda part, _: inflect_word(part, case, gender, application_type="givenName"),
    )


def inflect_patronymic_name(name, gender, case):
    return _inflect_parts(
        name,
        lambda part, _: inflect_word(
            part, case, gender, application_type="patronymicName", strict=True
        ),
    )


def _is_uncertain_family_name(part, gender):
    if gender == FEMININE:
        return bool(_UNCERTAIN_FEMININE.search(part))
    if gender == MASCULINE:
        return bool(_UNCERTAIN_MASCULINE.search(part))
    return False


def resolve_family_word_class(part, gender):
    """Word class the forward engine would use for this family-name part."""
    if _is_uncertain_family_name(part, gender):
        return classify_family_name(part)
    return None


def inflect_family_name(name, gender, case):
    def inflect_part(part, is_last):
        if not is_last and is_monosyllable(part):
            return part
        word_class = resolve_family_word_class(part, gender)
        return inflect_word(
            part, case, gender, word_class=word_class, application_type="familyName"
        )

    return _inflect_parts(name, inflect_part)
