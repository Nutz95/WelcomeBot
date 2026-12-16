#Requires -Version 5.1
<#
.SYNOPSIS
  Deploy maixcam/<App> to the MaixCam over SSH (zip+scp, no tar pipe).

.DESCRIPTION
  Builds a clean zip (no __pycache__/dist), uploads it, extracts under
  WELCOMEBOT_CAM_REMOTE_DIR. Optional -InstallApp runs app_store_cli install
  so the app appears in the Maix launcher (same end-state as MaixVision deploy).

  Env: WELCOMEBOT_CAM_WIFI_HOST (preferred) or WELCOMEBOT_CAM_HOST, …
#>
param(
    [ValidateSet("cam1_gesture")]
    [string]$App = "cam1_gesture",
    [switch]$InstallApp,
    [switch]$SkipRestart,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
$SourceDir = Join-Path $Root "maixcam\$App"

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

if (-not (Test-Path -LiteralPath $SourceDir)) {
    throw "Missing source folder: maixcam\$App"
}
$mainPy = Join-Path $SourceDir "main.py"
if (-not (Test-Path -LiteralPath $mainPy)) {
    throw "maixcam\$App has no main.py (required for MaixVision / device entrypoint)."
}

$CamHost = $env:WELCOMEBOT_CAM_WIFI_HOST
if (-not $CamHost) {
    $CamHost = $env:WELCOMEBOT_CAM_HOST
}
if (-not $CamHost) {
    throw "Set WELCOMEBOT_CAM_WIFI_HOST or WELCOMEBOT_CAM_HOST (env or .env)."
}
$CamUser = $env:WELCOMEBOT_CAM_USER
if (-not $CamUser) {
    $CamUser = "root"
}
$RemoteDir = $env:WELCOMEBOT_CAM_REMOTE_DIR
if (-not $RemoteDir) {
    $RemoteDir = "/root/welcomebot-$($App.Replace('_', '-'))"
}
$SshPort = $env:WELCOMEBOT_CAM_SSH_PORT
if (-not $SshPort) {
    $SshPort = "22"
}

$remoteTarget = "${CamUser}@${CamHost}:${RemoteDir}"
$sshTarget = "${CamUser}@${CamHost}"
$sshArgs = @("-p", $SshPort, "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=8")
$scpArgs = @("-P", $SshPort, "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=8")

Write-Step -Message "Deploy maixcam/$App -> $remoteTarget"

$stage = Join-Path $env:TEMP ("welcomebot-maixcam-" + [guid]::NewGuid().ToString("N"))
$zipPath = Join-Path $env:TEMP ("welcomebot-" + $App + ".zip")
$remoteZip = "/tmp/welcomebot-$App.zip"
$remotePkgZip = "/tmp/welcomebot-$App-maixpkg.zip"

if ($WhatIf) {
    Write-Host "WHATIF: zip $SourceDir -> scp $remoteZip -> extract $RemoteDir"
    if ($InstallApp) {
        Write-Host "WHATIF: app_store_cli install $remoteZip"
    }
    if (-not $SkipRestart) {
        Write-Host "WHATIF: restart python $RemoteDir/main.py"
    }
    exit 0
}

try {
    New-Item -ItemType Directory -Force -Path $stage | Out-Null
    Get-ChildItem -LiteralPath $SourceDir -Force | Where-Object {
        $_.Name -notin @("__pycache__", "dist", ".git") -and
        $_.Extension -ne ".pyc"
    } | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $stage $_.Name) -Recurse -Force
    }
    Get-ChildItem -LiteralPath $stage -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
        Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

    if (Test-Path -LiteralPath $zipPath) {
        Remove-Item -LiteralPath $zipPath -Force
    }
    Write-Step -Message "Build deploy zip"
    Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zipPath -Force

    & ssh @sshArgs $sshTarget "mkdir -p '$RemoteDir/logs'"
    if ($LASTEXITCODE -ne 0) {
        throw "ssh mkdir failed with exit $LASTEXITCODE"
    }

    Write-Step -Message "Upload zip"
    & scp @scpArgs $zipPath "${CamUser}@${CamHost}:$remoteZip"
    if ($LASTEXITCODE -ne 0) {
        throw "scp zip failed with exit $LASTEXITCODE"
    }

    Write-Step -Message "Extract on device"
    $extract = @"
set -e
mkdir -p '$RemoteDir'
python3 - <<'PY'
import zipfile
zipfile.ZipFile('$remoteZip').extractall('$RemoteDir')
print('extracted')
PY
"@
    $extract = $extract.Replace("`r", "")
    $extractB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($extract))
    & ssh @sshArgs $sshTarget "echo $extractB64 | base64 -d | bash"
    if ($LASTEXITCODE -ne 0) {
        throw "remote extract failed with exit $LASTEXITCODE"
    }

    if ($InstallApp) {
        $pkgZip = Get-ChildItem -LiteralPath (Join-Path $SourceDir "dist") -Filter "*.zip" -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
        if ($null -eq $pkgZip) {
            throw "No dist/*.zip — run .\Package-MaixCam.ps1 first (maixtool release)."
        }
        Write-Step -Message "Upload Maix package $($pkgZip.Name)"
        & scp @scpArgs $pkgZip.FullName "${CamUser}@${CamHost}:$remotePkgZip"
        if ($LASTEXITCODE -ne 0) {
            throw "scp package zip failed with exit $LASTEXITCODE"
        }
        Write-Step -Message "Install into Maix launcher (app_store_cli)"
        & ssh @sshArgs $sshTarget "app_store_cli install '$remotePkgZip' && echo app-installed"
        if ($LASTEXITCODE -ne 0) {
            throw "app_store_cli install failed with exit $LASTEXITCODE"
        }
    }

    if (-not $SkipRestart) {
        Write-Step -Message "Restart device entrypoint (SSH debug path)"
        $restart = @'
mkdir -p '__REMOTE__/logs'
pkill -f '__REMOTE__/main.py' >/dev/null 2>&1 || true
cd '__REMOTE__'
export WELCOMEBOT_MQTT_HOST="${WELCOMEBOT_MQTT_HOST:-__MQTT_HOST__}"
setsid nohup python3 main.py >> logs/app.log 2>&1 </dev/null &
echo maixcam-started
exit 0
'@
        $restart = $restart.Replace('__REMOTE__', $RemoteDir).Replace("`r", "")
        # Prefer explicit MQTT host, then Pi host from .env, else USB gadget default.
        $mqttHost = $env:WELCOMEBOT_MQTT_HOST
        if (-not $mqttHost) { $mqttHost = $env:WELCOMEBOT_RPI_HOST }
        if (-not $mqttHost) { $mqttHost = "192.168.4.1" }
        $restart = $restart.Replace('__MQTT_HOST__', $mqttHost)
        $restartB64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($restart))
        & ssh @sshArgs $sshTarget "echo $restartB64 | base64 -d | bash"
        if ($LASTEXITCODE -ne 0) {
            throw "ssh restart failed with exit $LASTEXITCODE"
        }
    }
}
finally {
    if (Test-Path -LiteralPath $stage) {
        Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Deploy OK: $remoteTarget" -ForegroundColor Green
Write-Host "SSH run: export WELCOMEBOT_MQTT_HOST=<pi-ip>; python3 $RemoteDir/main.py" -ForegroundColor Cyan
Write-Host "Packaged app: use launcher, tap EXIT (top-right) to leave." -ForegroundColor Cyan
