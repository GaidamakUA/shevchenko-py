"""Grammatical gender detection from given-name / patronymic endings."""

import json
import re
from functools import lru_cache
from importlib import resources

from ._language import FEMININE, MASCULINE


@lru_cache(maxsize=None)
def _load_detector(file_name):
    data = resources.files(__package__).joinpath(f"data/{file_name}")
    rules = json.loads(data.read_text(encoding="utf-8"))
    return (
        re.compile(rules["masculine"], re.IGNORECASE),
        re.compile(rules["feminine"], re.IGNORECASE),
    )


def _detect(word, file_name):
    masculine_pattern, feminine_pattern = _load_detector(file_name)
    masculine_match = masculine_pattern.search(word)
    feminine_match = feminine_pattern.search(word)
    if masculine_match and not feminine_match:
        return MASCULINE
    if feminine_match and not masculine_match:
        return FEMININE
    if masculine_match and feminine_match:
        # Both endings match: the longer match wins, ties go to feminine.
        if len(masculine_match.group(0)) > len(feminine_match.group(0)):
            return MASCULINE
        return FEMININE
    return None


def detect_gender(given_name=None, patronymic_name=None):
    """Return "masculine"/"feminine", or None when undetectable."""
    if patronymic_name:
        return _detect(patronymic_name.lower(), "patronymic-name-rules.json")
    if given_name:
        return _detect(given_name.lower(), "given-name-rules.json")
    return None
