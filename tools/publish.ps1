# One-command PyPI publish: rebuild dist, run the release gate, upload.
#
# Run from anywhere: .\tools\publish.ps1
# Credentials come from the project-local .pypirc (gitignored).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

if (-not (Test-Path .pypirc)) {
    Write-Error ".pypirc not found in the project root"
}
if (Select-String -Path .pypirc -Pattern "PASTE-YOUR-PYPI-TOKEN-HERE" -Quiet) {
    Write-Error ".pypirc still has the placeholder - paste your real PyPI token"
}

Remove-Item dist\* -Force -ErrorAction SilentlyContinue
python -m build
if ($LASTEXITCODE) { exit $LASTEXITCODE }
python tools/check_release.py
if ($LASTEXITCODE) { exit $LASTEXITCODE }
python -m twine upload --config-file .pypirc @((Get-ChildItem dist\*).FullName)
exit $LASTEXITCODE
