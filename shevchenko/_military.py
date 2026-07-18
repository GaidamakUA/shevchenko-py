"""Inflection of military ranks and appointments (port of shevchenko-ext-military)."""

import json
import re
from functools import lru_cache

from ._data import read_text
from ._inflector import inflect_word

RANK = "militaryRank"
APPOINTMENT = "militaryAppointment"

_DELIMITERS_START = re.compile(r'^["\'()]+')
_DELIMITERS_END = re.compile(r'["\'()]+$')


@lru_cache(maxsize=None)
def _load_json(file_name):
    return json.loads(read_text(file_name))


def _matches_all(patterns, word):
    return all(re.search(pattern, word, re.IGNORECASE) for pattern in patterns)


def word_class(word):
    """Word class ("noun"/"adjective") the classifier rules assign, or None."""
    for rule in _load_json("military-word-classes.json"):
        if _matches_all(rule["include"], word):
            return rule["wordClass"]
    return None


def _inflect_single_word(word, case):
    core = word
    start_match = _DELIMITERS_START.search(core)
    start = start_match.group(0) if start_match else ""
    core = core[len(start):]
    end_match = _DELIMITERS_END.search(core)
    end = end_match.group(0) if end_match else ""
    core = core[: len(core) - len(end)] if end else core

    for rule in _load_json("military-word-classes.json"):
        if _matches_all(rule["include"], core):
            inflected = inflect_word(
                core, case, rule["gender"], word_class=rule["wordClass"]
            )
            return start + inflected + end
    return word


def inflect_military(text, case, use_case):
    """Inflect a military rank or appointment phrase word by word.

    Words not recognized by the classifier rules (proper names, abbreviations,
    already-genitive qualifiers) are left unchanged.
    """
    hyphenation_rules = _load_json("military-hyphenation.json")
    result = []
    for word in text.split(" "):
        hyphenated = any(
            (rule.get("useCase") is None or rule["useCase"] == use_case)
            and _matches_all(rule["include"], word)
            for rule in hyphenation_rules
        )
        if hyphenated:
            result.append(
                "-".join(_inflect_single_word(part, case) for part in word.split("-"))
            )
        else:
            result.append(_inflect_single_word(word, case))
    return " ".join(result)
