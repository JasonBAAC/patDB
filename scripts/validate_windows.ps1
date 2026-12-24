param([string]$Python = "python", [string]$Report = "release-validation.json")
& $Python (Join-Path $PSScriptRoot "validate_release.py") --report $Report
exit $LASTEXITCODE
