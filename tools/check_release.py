"""Pre-publish sanity checks for shevchenko-py.

Dev-only; catches the mistakes that have actually happened: dist/
artifacts built before the latest commit, uncommitted changes left out of
a release, and re-uploading a version that is already live on PyPI.

Run: python tools/check_release.py
"""

import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shevchenko import __version__ as VERSION  # noqa: E402

PACKAGE_NAME = "shevchenko-py"


def _git(*args):
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()


def check_git_clean():
    status = _git("status", "--porcelain")
    if status:
        return False, "working tree has uncommitted changes:\n" + status
    return True, "working tree is clean"


def check_dist_fresh():
    dist = ROOT / "dist"
    expected = {
        f"shevchenko_py-{VERSION}-py3-none-any.whl",
        f"shevchenko_py-{VERSION}.tar.gz",
    }
    found = {p.name for p in dist.glob("*")} if dist.exists() else set()
    missing = expected - found
    if missing:
        return False, f"dist/ is missing build artifacts: {', '.join(sorted(missing))} (run `python -m build`)"
    last_commit = int(_git("log", "-1", "--format=%at"))
    stale = [
        name for name in expected if (dist / name).stat().st_mtime < last_commit
    ]
    if stale:
        return False, f"dist/ artifacts predate the latest commit, rebuild: {', '.join(stale)}"
    return True, f"dist/ artifacts for {VERSION} are present and newer than HEAD"


def check_not_already_published():
    url = f"https://pypi.org/pypi/{PACKAGE_NAME}/json"
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            data = json.load(response)
    except (urllib.error.URLError, TimeoutError, OSError):
        return None, "could not reach PyPI to check (skipped)"
    if VERSION in data.get("releases", {}):
        return False, f"{PACKAGE_NAME} {VERSION} is already published on PyPI -- bump the version"
    return True, f"{PACKAGE_NAME} {VERSION} is not yet on PyPI"


def main():
    checks = [check_git_clean, check_dist_fresh, check_not_already_published]
    print(f"checking release readiness for {PACKAGE_NAME} {VERSION}\n")
    blocked = False
    for check in checks:
        result, message = check()
        label = "SKIP" if result is None else ("OK" if result else "FAIL")
        print(f"[{label}] {message}")
        if result is False:
            blocked = True
    print()
    if blocked:
        print("not ready to publish")
        sys.exit(1)
    print("ready to publish")


if __name__ == "__main__":
    main()
