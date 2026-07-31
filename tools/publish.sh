#!/bin/sh
# One-command PyPI publish: rebuild dist, run the release gate, upload.
#
# Run from anywhere: sh tools/publish.sh
# Credentials come from the project-local .pypirc (gitignored).
set -e
cd "$(dirname "$0")/.."

if [ ! -f .pypirc ]; then
    echo "error: .pypirc not found in the project root" >&2
    exit 1
fi
if grep -q "PASTE-YOUR-PYPI-TOKEN-HERE" .pypirc; then
    echo "error: .pypirc still has the placeholder - paste your real PyPI token" >&2
    exit 1
fi

rm -f dist/*
python -m build
python tools/check_release.py
python -m twine upload --config-file .pypirc dist/*
