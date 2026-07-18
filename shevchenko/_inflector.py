"""Regex-driven word declension engine (port of shevchenko-js word-declension)."""

import json
import re
from functools import lru_cache

from ._data import read_text
from ._language import copy_letter_case

# Python's stdlib `re` rejects variable-width lookbehinds, which two upstream
# rules use. Both are only ever evaluated as boolean searches, so they can be
# rewritten into equivalent lookbehind-free / fixed-width forms.
_PATTERN_REWRITES = {
    "((?<=[аеєиіїоуюя].*[аеєиіїоуюя].*л)|(?<=[аеєиіїоуюя].*[^л]))ок$": (
        "([аеєиіїоуюя].*[аеєиіїоуюя].*л|[аеєиіїоуюя].*[^л])ок$"
    ),
    "(?<!ус|в|н)ин$": "(?<!ус)(?<!в)(?<!н)ин$",
}


@lru_cache(maxsize=None)
def _compile(pattern):
    return re.compile(_PATTERN_REWRITES.get(pattern, pattern), re.IGNORECASE)


def _load_rules():
    rules = json.loads(read_text("declension-rules.json"))
    rules.sort(key=lambda rule: rule["priority"], reverse=True)
    return rules


_RULES = _load_rules()


def _apply_rule(rule, word, case):
    # Cases with no commands are omitted from the data entirely (word unchanged).
    commands = rule["grammaticalCases"].get(case)
    if not commands:
        return word
    commands_by_group = commands[0]
    modify = _compile(rule["pattern"]["modify"])

    def replace(match):
        parts = []
        for group_index in range(modify.groups):
            value = match.group(group_index + 1) or ""
            command = commands_by_group.get(str(group_index))
            if command is not None:
                if command["action"] == "replace":
                    value = command["value"]
                else:  # append
                    value += command["value"]
            parts.append(value)
        return "".join(parts)

    return copy_letter_case(word, modify.sub(replace, word))


def inflect_word(word, case, gender, word_class=None, application_type=None, strict=False):
    """Inflect a single word, applying the highest-priority matching rule.

    ``application_type`` limits rules to a usage ("givenName", "patronymicName",
    "familyName"); non-strict matching also admits rules with no usage listed.
    Returns the word unchanged when no rule matches.
    """
    for rule in _RULES:
        if gender not in rule["gender"]:
            continue
        if application_type is not None:
            applications = rule["applicationType"]
            if strict:
                if application_type not in applications:
                    continue
            elif applications and application_type not in applications:
                continue
        if word_class is not None and rule["wordClass"] != word_class:
            continue
        if not _compile(rule["pattern"]["find"]).search(word):
            continue
        return _apply_rule(rule, word, case)
    return word
