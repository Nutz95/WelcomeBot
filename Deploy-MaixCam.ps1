#Requires -Version 5.1
<#
.SYNOPSIS
  Sync the maixcam/ tree to a MaixCam2 over SSH and optionally restart the app.

.DESCRIPTION
  Reads connection settings from the environment (or optional .env at repo root).
  Does not hardcode camera IPs or passwords. Uses one recursive scp after mkdir.

.PARAMETER SkipRestart
  Only copy files; do not restart the remote process.

.PARAMETER WhatIf
  Print resolved actions without running scp/ssh.
#>
param(
    [switch]$SkipRestart,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"
$SourceDir = Join-Path $Root "maixcam"

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
Import-DotEnv -Path (Join-Path $Root ".env")

if (-not (Test-Path -LiteralPath $SourceDir)) {
    throw "Missing source folder: maixcam"
}

$CamHost = $env:WELCOMEBOT_CAM_HOST
if (-not $CamHost) {
    throw "Set WELCOMEBOT_CAM_HOST (env or .env) to the MaixCam IP/hostname."
}
$CamUser = $env:WELCOMEBOT_CAM_USER
if (-not $CamUser) {
    $CamUser = "root"
}
$RemoteDir = $env:WELCOMEBOT_CAM_REMOTE_DIR
if (-not $RemoteDir) {
    $RemoteDir = "/root/welcomebot-maixcam"
}
$SshPort = $env:WELCOMEBOT_CAM_SSH_PORT
if (-not $SshPort) {
    $SshPort = "22"
}

$remoteTarget = "${CamUser}@${CamHost}:${RemoteDir}"
$sshTarget = "${CamUser}@${CamHost}"
$sshArgs = @("-p", $SshPort, "-o", "StrictHostKeyChecking=accept-new")
$scpArgs = @("-P", $SshPort, "-o", "StrictHostKeyChecking=accept-new", "-r")

Write-Step -Message "Deploy maixcam -> $remoteTarget"

if ($WhatIf) {
    Write-Host "WHATIF: ssh mkdir -p $RemoteDir"
    Write-Host "WHATIF: scp -r maixcam/. $remoteTarget/"
    if (-not $SkipRestart) {
        Write-Host "WHATIF: ssh restart python $RemoteDir/main.py"
    }
    exit 0
}

& ssh @sshArgs $sshTarget "mkdir -p '$RemoteDir'"
if ($LASTEXITCODE -ne 0) {
    throw "ssh mkdir failed with exit $LASTEXITCODE"
}

$uploadSource = Join-Path $SourceDir "."
& scp @scpArgs $uploadSource "${remoteTarget}/"
if ($LASTEXITCODE -ne 0) {
    throw "scp failed with exit $LASTEXITCODE"
}

if (-not $SkipRestart) {
    Write-Step -Message "Restart device entrypoint"
    $restartCmd = "mkdir -p '$RemoteDir/logs'; pkill -f '$RemoteDir/main.py' >/dev/null 2>&1 || true; cd '$RemoteDir' && nohup python3 main.py >> logs/app.log 2>&1 &"
    & ssh @sshArgs $sshTarget $restartCmd
    if ($LASTEXITCODE -ne 0) {
        throw "ssh restart failed with exit $LASTEXITCODE"
    }
}

Write-Host "Deploy OK: $remoteTarget" -ForegroundColor Green
