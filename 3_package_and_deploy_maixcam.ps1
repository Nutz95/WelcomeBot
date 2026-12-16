#Requires -Version 5.1
<#
.SYNOPSIS
  Package cam1_gesture and install it into the MaixCam launcher.

.DESCRIPTION
  Runs Package-MaixCam.ps1, then Deploy-MaixCam.ps1 -InstallApp -SkipRestart.

  app_store_cli install replaces /maixapp/apps/welcomebot (the launcher app).
  Re-open WelcomeBot from the launcher to load the new files.
  Wi-Fi is only the deploy path. Runtime video + MQTT stay on USB
  (camera 192.168.4.3, Pi broker 192.168.4.1).
#>
param(
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

& (Join-Path $Root "Package-MaixCam.ps1") -WhatIf:$WhatIf
if (-not $?) {
    exit 1
}

& (Join-Path $Root "Deploy-MaixCam.ps1") -InstallApp -SkipRestart -WhatIf:$WhatIf
if (-not $?) {
    exit 1
}

Write-Host ""
Write-Host "Launcher app updated: /maixapp/apps/welcomebot" -ForegroundColor Green
Write-Host "On the camera, quit the running app (EXIT) and open WelcomeBot again." -ForegroundColor Green
