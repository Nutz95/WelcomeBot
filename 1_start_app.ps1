#Requires -Version 5.1
<#
.SYNOPSIS
  Load .env, use the repo venv, and start the FastAPI host app.
#>
param(
    [string]$HostAddress = "127.0.0.1",
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
Set-Location $Root

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-WelcomeBotVenv.ps1")
Import-DotEnv -Path (Join-Path $Root ".env")
$python = Resolve-WelcomeBotVenv -RepoRoot $Root

Write-Step -Message "Start welcomebot on http://${HostAddress}:$Port"
& $python -m uvicorn welcomebot.app_factory:app --host $HostAddress --port $Port --reload --no-access-log
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
