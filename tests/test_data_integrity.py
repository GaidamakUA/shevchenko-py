"""Every regex in the shipped data must compile under Python `re`.

Runtime compilation is lazy, so this is the fail-fast guard for re-syncs of
upstream rules that might introduce unsupported patterns (see
_PATTERN_REWRITES in shevchenko/_inflector.py).
"""

from shevchenko._gender import _load_detector
from shevchenko._inflector import _RULES, _compile
from shevchenko._military import _load_json


def test_declension_rule_patterns_compile():
    for rule in _RULES:
        _compile(rule["pattern"]["find"])
        _compile(rule["pattern"]["modify"])


def test_military_patterns_compile():
    for file_name in ("military-word-classes.json", "military-hyphenation.json"):
        for rule in _load_json(file_name):
            for pattern in rule["include"]:
                _compile(pattern)


def test_gender_patterns_compile():
    _load_detector("given-name-rules.json")
    _load_detector("patronymic-name-rules.json")
