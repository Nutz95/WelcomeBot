#Requires -Version 5.1
<#
.SYNOPSIS
  Local quality gate for WelcomeBot (unit + python_guardrails).
#>

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
Set-Location $Root

. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-WelcomeBotVenv.ps1")

$python = "python"
$venvPython = Join-Path $Root ".venv\Scripts\python.exe"
if (Test-Path -LiteralPath $venvPython) {
    $python = $venvPython
}

Write-Step -Message "WelcomeBot tests"
& $python -m pytest tests
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

Write-Host "OK" -ForegroundColor Green
