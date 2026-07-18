# shevchenko-py

Ukrainian grammatical-case declension of **personal names**, **military ranks**, and
**military appointments**. A minimal, dependency-free Python port of
[shevchenko-js](https://github.com/tooleks/shevchenko-js) and
[shevchenko-ext-military](https://github.com/tooleks/shevchenko-ext-military).

- Zero runtime dependencies (pure Python ≥ 3.9, stdlib only)
- All 7 Ukrainian grammatical cases
- Gender auto-detection from the patronymic or given name
- The upstream ML surname classifier reimplemented as ~30 lines of pure Python

## Install

```sh
pip install .
```

## Usage

```python
import shevchenko

shevchenko.in_genitive(
    given_name="Тарас",
    patronymic_name="Григорович",
    family_name="Шевченко",
    military_rank="старший солдат",
    military_appointment="заступник командира взводу",
)
# {'given_name': 'Тараса', 'patronymic_name': 'Григоровича',
#  'family_name': 'Шевченка', 'military_rank': 'старшого солдата',
#  'military_appointment': 'заступника командира взводу'}
```

Available functions: `in_nominative`, `in_genitive`, `in_dative`, `in_accusative`,
`in_ablative` (орудний), `in_locative`, `in_vocative`, plus `in_case(case, ...)`
with a case name from `shevchenko.CASES`.

Fields (all optional, at least one required): `given_name`, `patronymic_name`,
`family_name`, `military_rank`, `military_appointment`. Input may be a dict, kwargs,
or both. Letter case of the input is preserved (`ШЕВЧЕНКО` → `ШЕВЧЕНКА`).

`gender` (`"masculine"`/`"feminine"`) is required only for name fields and is
auto-detected from the patronymic or given name when omitted:

```python
shevchenko.in_dative(family_name="Шевченко", patronymic_name="Григорович")
# {'patronymic_name': 'Григоровичу', 'family_name': 'Шевченку'}

shevchenko.detect_gender(patronymic_name="Григорівна")
# 'feminine'
```

Words inside rank/appointment phrases that the rules don't recognize
(proper names, abbreviations, qualifiers already in genitive) are left unchanged:

```python
shevchenko.in_ablative(military_appointment='оператор БПЛА "Фурія"')
# {'military_appointment': 'оператором БПЛА "Фурія"'}
```

## Fidelity

Tested against the complete upstream corpora (2334 fixtures: every anthroponym
test case, every rank and appointment in all 7 cases, and the 1144-name gender
detection dataset) and differentially verified against the live JS library on
3990 additional word/case combinations — zero mismatches. All upstream
functional unit tests (letter case, syllables, alphabet encoding, classifier
input encoding and decode threshold) are ported; upstream's input-validation
suite is not, since this port's API surface deliberately differs. Two upstream military fixtures ("Токар", "Старший токар") are
skipped: their expected data is stale and contradicts the current upstream engine
itself.

## How it works

Declension is rule-based: ~400 regex rules from upstream (`shevchenko/data/`)
keyed by gender, word class, and usage, applied by priority. Surnames whose word
class is ambiguous (e.g. feminine `-а/-я`, masculine `-ий/-ой/-их`) are
classified noun-vs-adjective by the upstream neural network — an
Embedding→SimpleRNN(16)→Dense model small enough (4 KB) to run in pure Python
(`shevchenko/_classifier.py`). Two upstream regexes use variable-width
lookbehinds unsupported by Python's `re` and are rewritten to equivalent forms at
load time (`shevchenko/_inflector.py`).

## License

MIT. Declension rules, gender rules, model weights, and test corpora are from
shevchenko-js © Oleksandr Tolochko et al., MIT-licensed.
