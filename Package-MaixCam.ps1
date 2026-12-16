#Requires -Version 5.1
<#
.SYNOPSIS
  Build a MaixCam app package without opening MaixVision.

.DESCRIPTION
  Prefers `maixtool release` when installed (same as MaixVision packaging).
  Falls back to a zip of app.yaml + listed sources under maixcam/<App>/dist/.

  Then install on device:
    .\Deploy-MaixCam.ps1 -InstallApp
  or copy dist/*.zip and run: app_store_cli install /tmp/….zip
#>
param(
    [ValidateSet("cam1_gesture")]
    [string]$App = "cam1_gesture",
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$SourceDir = Join-Path $Root "maixcam\$App"
$DistDir = Join-Path $SourceDir "dist"
$YamlPath = Join-Path $SourceDir "app.yaml"

if (-not (Test-Path -LiteralPath $SourceDir)) {
    throw "Missing maixcam\$App"
}
if (-not (Test-Path -LiteralPath $YamlPath)) {
    throw "Missing app.yaml in maixcam\$App"
}

Write-Host "==> Package maixcam/$App" -ForegroundColor Cyan

if ($WhatIf) {
    Write-Host "WHATIF: maixtool release (or zip fallback) -> maixcam/$App/dist/"
    exit 0
}

New-Item -ItemType Directory -Force -Path $DistDir | Out-Null
$maixtool = Get-Command maixtool -ErrorAction SilentlyContinue
if ($maixtool) {
    Push-Location $SourceDir
    try {
        & maixtool release
        if ($LASTEXITCODE -ne 0) {
            throw "maixtool release failed with exit $LASTEXITCODE"
        }
    }
    finally {
        Pop-Location
    }
    Write-Host "Package OK via maixtool — see maixcam/$App/dist/" -ForegroundColor Green
    exit 0
}

Write-Host "maixtool not found — building zip fallback (pip install maixtool for official packages)" -ForegroundColor Yellow
$zipName = "maix-welcomebot-fallback.zip"
$zipPath = Join-Path $DistDir $zipName
$stage = Join-Path $env:TEMP ("welcomebot-pkg-" + [guid]::NewGuid().ToString("N"))
try {
    New-Item -ItemType Directory -Force -Path $stage | Out-Null
    $files = @(
        "app.yaml",
        "main.py",
        "arm_angle_sample.py",
        "cvi_runtime_preloader.py",
        "exit_button_rect.py",
        "exit_overlay.py",
        "exit_touch_button.py",
        "frame_ticket.py",
        "jpeg_stream_service.py",
        "keypoint_visibility.py",
        "landmark_point.py",
        "largest_facing_pose.py",
        "latest_mqtt_sender.py",
        "launcher_releaser.py",
        "maix_pose_backend.py",
        "mqtt_publisher.py",
        "pose_body.py",
        "pose_detection_view.py",
        "pose_event.py",
        "pose_point_parser.py",
        "pose_reader.py",
        "pose_sample.py",
        "pose_source_port.py",
        "right_arm_angle.py",
        "run_ssh.sh",
        "streamable_frame.py"
    )
    foreach ($name in $files) {
        $src = Join-Path $SourceDir $name
        if (-not (Test-Path -LiteralPath $src)) {
            throw "Missing package file: $name"
        }
        Copy-Item -LiteralPath $src -Destination (Join-Path $stage $name) -Force
    }
    if (Test-Path -LiteralPath $zipPath) {
        Remove-Item -LiteralPath $zipPath -Force
    }
    Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zipPath -Force
}
finally {
    if (Test-Path -LiteralPath $stage) {
        Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Package OK (fallback): $zipPath" -ForegroundColor Green
Write-Host "Install: .\Deploy-MaixCam.ps1 -InstallApp   OR   app_store_cli install <zip>" -ForegroundColor Cyan
