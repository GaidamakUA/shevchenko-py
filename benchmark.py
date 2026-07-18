"""Micro-benchmarks for shevchenko-py. Run: python benchmark.py"""

import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

import shevchenko


def bench(label, fn, min_seconds=0.5):
    fn()  # warm up (lazy loads, lru caches)
    # Calibrate iteration count to the target duration.
    n, elapsed = 1, 0.0
    while True:
        start = time.perf_counter()
        for _ in range(n):
            fn()
        elapsed = time.perf_counter() - start
        if elapsed >= min_seconds:
            break
        n = max(n + 1, int(n * min_seconds / max(elapsed, 1e-9) * 1.2))
    per_call = elapsed / n
    print(f"{label:<52} {per_call * 1e6:>9,.0f} us/call {1 / per_call:>11,.0f} ops/s")
    return per_call


def bench_import():
    times = []
    for _ in range(5):
        result = subprocess.run(
            [sys.executable, "-c",
             "import time; t = time.perf_counter(); import shevchenko; "
             "print(time.perf_counter() - t)"],
            capture_output=True, text=True, cwd=Path(__file__).parent, check=True,
        )
        times.append(float(result.stdout))
    print(f"{'cold import (data load; regexes compile lazily)':<52} "
          f"{statistics.median(times) * 1e3:>9,.1f} ms (median of 5)")


def main():
    print(f"Python {sys.version.split()[0]}, shevchenko {shevchenko.__version__}\n")
    bench_import()

    full = dict(
        given_name="Тарас", patronymic_name="Григорович", family_name="Шевченко",
        military_rank="старший солдат",
        military_appointment="заступник командира взводу",
    )
    bench("full input (3 names + rank + appointment), 1 case",
          lambda: shevchenko.in_genitive(full))
    bench("full input, all 7 cases",
          lambda: [shevchenko.in_case(c, full) for c in shevchenko.CASES])
    bench("given_name only",
          lambda: shevchenko.in_genitive(gender="masculine", given_name="Тарас"))
    bench("family_name, unambiguous (no classifier)",
          lambda: shevchenko.in_genitive(gender="masculine", family_name="Шевченко"))
    bench("family_name, classifier cache hit",
          lambda: shevchenko.in_genitive(gender="feminine", family_name="Малих"))
    from shevchenko._classifier import classify_family_name

    def rnn_uncached():
        classify_family_name.cache_clear()
        shevchenko.in_genitive(gender="feminine", family_name="Задорожня")

    bench("family_name, classifier RNN inference (uncached)", rnn_uncached)
    bench("family_name, classifier RNN inference (memoized)",
          lambda: shevchenko.in_genitive(gender="feminine", family_name="Задорожня"))
    bench("military_rank (2 words)",
          lambda: shevchenko.in_genitive(military_rank="старший солдат"))
    bench("military_appointment (3 words)",
          lambda: shevchenko.in_genitive(
              military_appointment="заступник командира взводу"))
    bench("detect_gender (patronymic)",
          lambda: shevchenko.detect_gender(patronymic_name="Григорович"))

    from shevchenko._inverse import _military_word_candidates, _part_candidates

    def uncached(fn):
        def run():
            _part_candidates.cache_clear()
            _military_word_candidates.cache_clear()
            fn()
        return run

    print()
    bench("to_nominative: full person, case unknown (uncached)",
          uncached(lambda: shevchenko.to_nominative(
              given_name="Тараса", patronymic_name="Григоровича",
              family_name="Шевченка")))
    bench("to_nominative: full person, case unknown (memoized)",
          lambda: shevchenko.to_nominative(
              given_name="Тараса", patronymic_name="Григоровича",
              family_name="Шевченка"))
    bench("to_nominative: full person, case known",
          lambda: shevchenko.to_nominative(
              given_name="Тараса", patronymic_name="Григоровича",
              family_name="Шевченка", case="genitive"))
    bench("to_nominative: family name only, case known",
          lambda: shevchenko.to_nominative(
              family_name="Шевченка", gender="masculine", case="genitive"))
    bench("to_nominative: patronymic only",
          lambda: shevchenko.to_nominative(patronymic_name="Григоровича"))
    bench("to_nominative: military rank (uncached)",
          uncached(lambda: shevchenko.to_nominative(
              military_rank="старшого солдата")))
    bench("to_nominative: military rank (memoized)",
          lambda: shevchenko.to_nominative(military_rank="старшого солдата"))
    bench("to_nominative: military appointment (memoized)",
          lambda: shevchenko.to_nominative(
              military_appointment="заступника командира взводу"))
    bench("to_nominative: already-nominative input",
          lambda: shevchenko.to_nominative(
              given_name="Тарас", family_name="Шевченко", gender="masculine"))

    corpus = json.loads(
        (Path(__file__).parent / "tests" / "data" / "anthroponyms.json")
        .read_text(encoding="utf-8"))

    def run_corpus():
        for item in corpus:
            nominative = item["grammaticalCases"]["nominative"]
            for case in shevchenko.CASES:
                shevchenko.in_case(
                    case,
                    gender=item["gender"],
                    given_name=nominative.get("givenName"),
                    patronymic_name=nominative.get("patronymicName"),
                    family_name=nominative.get("familyName"),
                )

    start = time.perf_counter()
    run_corpus()
    elapsed = time.perf_counter() - start
    people = len(corpus) * len(shevchenko.CASES)
    print(f"\ncorpus: {len(corpus)} people x 7 cases x 3 name fields = "
          f"{people} declensions in {elapsed:.2f}s "
          f"({people / elapsed:,.0f} full-name declensions/s)")


if __name__ == "__main__":
    main()
