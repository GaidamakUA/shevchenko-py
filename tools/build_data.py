"""Regenerate shevchenko/data/ from the upstream clones in reference/.

Dev-only; the packaged library never runs this. It shrinks the runtime data
without changing behavior:

- declension rules: drops documentation-only keys (description, examples) and
  grammatical cases with no commands; minifies; verifies every regex compiles
  under Python `re` (surfacing new upstream patterns that need a rewrite in
  shevchenko._inflector._PATTERN_REWRITES);
- family-name classes: keeps only entries where the upstream cache actually
  overrides the neural network's own prediction — identical entries are dead
  weight since a cache miss reaches the same answer through the model;
- remaining JSON files: minified as-is.

Run: python tools/build_data.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = ROOT / "reference" / "shevchenko-js" / "src"
EXT = ROOT / "reference" / "shevchenko-ext-military" / "src"
DATA = ROOT / "shevchenko" / "data"

sys.path.insert(0, str(ROOT))


def write_min(obj, name):
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    (DATA / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"  {name}: {len(text.encode('utf-8')):,} bytes")


def build_declension_rules():
    from shevchenko._inflector import _compile

    source = JS / "word-declension" / "rules" / "artifacts" / "declension-rules.json"
    rules = json.loads(source.read_text(encoding="utf-8"))
    out = []
    for rule in rules:
        _compile(rule["pattern"]["find"])
        _compile(rule["pattern"]["modify"])
        out.append(
            {
                "wordClass": rule["wordClass"],
                "gender": rule["gender"],
                "priority": rule["priority"],
                "applicationType": rule["applicationType"],
                "pattern": rule["pattern"],
                "grammaticalCases": {
                    case: commands
                    for case, commands in rule["grammaticalCases"].items()
                    if commands
                },
            }
        )
    write_min(out, "declension-rules.json")
    print(f"  ({len(out)} rules)")


def build_family_name_classes():
    from shevchenko._classifier import _predict

    source = (
        JS
        / "anthroponym-declension"
        / "family-name-classifier"
        / "cache"
        / "incorrect-predictions.json"
    )
    cache = json.loads(source.read_text(encoding="utf-8"))
    kept = {
        word: word_class
        for word, word_class in cache.items()
        if _predict(word) != word_class
    }
    write_min(kept, "family-name-classes.json")
    print(f"  ({len(cache)} upstream entries, {len(kept)} true model corrections kept)")


def main():
    weights = (
        JS
        / "anthroponym-declension"
        / "family-name-classifier"
        / "artifacts"
        / "weights.bin"
    )
    (DATA / "classifier-weights.bin").write_bytes(weights.read_bytes())

    build_declension_rules()
    build_family_name_classes()

    for source, name in [
        (JS / "gender-detection" / "data" / "given-names-genders.json",
         "given-names.json"),
        (JS / "gender-detection" / "artifacts" / "given-name-rules.json",
         "given-name-rules.json"),
        (JS / "gender-detection" / "artifacts" / "patronymic-name-rules.json",
         "patronymic-name-rules.json"),
        (EXT / "word-classifier-rules.json", "military-word-classes.json"),
        (EXT / "word-hyphenation-rules.json", "military-hyphenation.json"),
    ]:
        write_min(json.loads(source.read_text(encoding="utf-8")), name)

    total = sum(f.stat().st_size for f in DATA.iterdir())
    print(f"total data: {total:,} bytes")


if __name__ == "__main__":
    main()
