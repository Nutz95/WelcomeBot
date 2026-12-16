#Requires -Version 5.1
<#
.SYNOPSIS
  Create .venv with Python 3.14 and install dependencies from requirements.txt.

.DESCRIPTION
  Host app targets CPython 3.14 (free-threaded / modern runtime). MaixCam device
  code stays on 3.13 separately — do not use this script for the camera image.
#>
param(
    [string]$Python = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
Set-Location $Root

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
Import-DotEnv -Path (Join-Path $Root ".env")

$requirements = Join-Path $Root "requirements.txt"
if (-not (Test-Path -LiteralPath $requirements)) {
    throw "Missing requirements.txt"
}

$launcher = $Python
$launcherArgs = @()
if (-not $launcher) {
    $launcher = "py"
    $launcherArgs = @("-3.14")
}

Write-Step -Message "Verify host interpreter is Python 3.14"
& $launcher @launcherArgs -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 14) else 1)"
if ($LASTEXITCODE -ne 0) {
    throw "Host setup requires Python 3.14. Install it or pass -Python path to a 3.14 executable."
}

$venvPython = Join-Path $Root ".venv\Scripts\python.exe"
$needsVenv = $true
if (Test-Path -LiteralPath $venvPython) {
    & $venvPython -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 14) else 1)"
    if ($LASTEXITCODE -eq 0) {
        $needsVenv = $false
    } else {
        Write-Step -Message "Existing .venv is not 3.14 — recreating"
        Remove-Item -LiteralPath (Join-Path $Root ".venv") -Recurse -Force
    }
}

if ($needsVenv) {
    Write-Step -Message "Create .venv with Python 3.14"
    & $launcher @launcherArgs -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        throw "python -m venv failed with exit $LASTEXITCODE"
    }
}

Write-Step -Message "Install requirements into .venv"
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    throw "pip upgrade failed with exit $LASTEXITCODE"
}
& $venvPython -m pip install -r $requirements
if ($LASTEXITCODE -ne 0) {
    throw "pip install failed with exit $LASTEXITCODE"
}

Write-Host "Setup OK (Python 3.14 host venv)" -ForegroundColor Green
