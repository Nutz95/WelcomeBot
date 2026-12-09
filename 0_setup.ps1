#Requires -Version 5.1
<#
.SYNOPSIS
  Create .venv and install Python dependencies from requirements.txt.
#>
param(
    [string]$Python = "python"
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

$venvPython = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython)) {
    Write-Step -Message "Create .venv with $Python"
    & $Python -m venv .venv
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

Write-Host "Setup OK" -ForegroundColor Green
