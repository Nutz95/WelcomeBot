#Requires -Version 5.1
<#
.SYNOPSIS
  Bootstrap SSH key auth to the Raspberry Pi host, then install Mosquitto (MQTT).

.DESCRIPTION
  Reads connection settings from the environment / .env only — no passwords in the script.
  Required:
    WELCOMEBOT_RPI_HOST   e.g. your-pi-host
    WELCOMEBOT_RPI_USER   e.g. pi
  Optional:
    WELCOMEBOT_RPI_SSH_PORT   default 22
    WELCOMEBOT_SSH_KEY_PATH   default %USERPROFILE%\.ssh\id_ed25519

  First run may prompt once for the Pi login password (and sudo if needed).
#>
param(
    [switch]$SkipMqtt,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
# Prefer .env for bootstrap hosts/users so editing the file and re-running works
# even if an older value is still set in this PowerShell session.
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

$RpiHost = $env:WELCOMEBOT_RPI_HOST
$RpiUser = $env:WELCOMEBOT_RPI_USER
$SshPort = $env:WELCOMEBOT_RPI_SSH_PORT
if (-not $SshPort) {
    $SshPort = "22"
}
$KeyPath = $env:WELCOMEBOT_SSH_KEY_PATH
if (-not $KeyPath) {
    $KeyPath = Join-Path $env:USERPROFILE ".ssh\id_ed25519"
}
$PubPath = "$KeyPath.pub"

if (-not $RpiHost) {
    throw "Set WELCOMEBOT_RPI_HOST (env or .env)."
}
if (-not $RpiUser) {
    throw "Set WELCOMEBOT_RPI_USER (env or .env), e.g. nra."
}
if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) {
    throw "OpenSSH client (ssh) not found in PATH."
}
if (-not (Get-Command ssh-keygen -ErrorAction SilentlyContinue)) {
    throw "OpenSSH client (ssh-keygen) not found in PATH."
}

function Test-TcpPortOpen {
    param(
        [Parameter(Mandatory = $true)][string]$TargetHost,
        [Parameter(Mandatory = $true)][int]$Port,
        [int]$TimeoutMs = 3000
    )
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $async = $client.BeginConnect($TargetHost, $Port, $null, $null)
        if (-not $async.AsyncWaitHandle.WaitOne($TimeoutMs, $false)) {
            return $false
        }
        $client.EndConnect($async)
        return $true
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

function Ensure-LocalEd25519Key {
    param([Parameter(Mandatory = $true)][string]$Path)
    $dir = Split-Path -Parent $Path
    if (-not (Test-Path -LiteralPath $dir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }
    $pub = "$Path.pub"
    if ((Test-Path -LiteralPath $Path) -and (Test-Path -LiteralPath $pub)) {
        return
    }
    Write-Step -Message "Generate local ed25519 key (no passphrase)"
    & ssh-keygen @("-t", "ed25519", "-f", $Path, "-N", "")
    if ($LASTEXITCODE -ne 0) {
        throw "ssh-keygen failed with exit $LASTEXITCODE"
    }
}

function Get-PublicKeyLine {
    param([Parameter(Mandatory = $true)][string]$Path)
    $raw = Get-Content -LiteralPath $Path -Raw
    $line = (($raw -replace "`r`n", "`n") -split "`n" |
        Where-Object { $_ -and $_.Trim() -ne "" } |
        Select-Object -First 1)
    if (-not $line) {
        throw "Empty public key at $Path"
    }
    return $line.Trim()
}

function Install-AuthorizedKey {
    param(
        [Parameter(Mandatory = $true)][string]$User,
        [Parameter(Mandatory = $true)][string]$TargetHost,
        [Parameter(Mandatory = $true)][string]$Port,
        [Parameter(Mandatory = $true)][string]$PubkeyLine,
        [Parameter(Mandatory = $true)][string]$IdentityFile
    )

    $remote = "${User}@${TargetHost}"
    $sshArgs = @(
        "-p", $Port,
        "-o", "StrictHostKeyChecking=accept-new",
        "-i", $IdentityFile
    )
    # Single-line remote cmd avoids Windows CRLF breaking Linux paths (.ssh$'\r').
    $remoteCmd = "mkdir -p ~/.ssh && chmod 700 ~/.ssh && touch ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys && (grep -qxF -- '$PubkeyLine' ~/.ssh/authorized_keys >/dev/null 2>&1 || printf '%s\n' '$PubkeyLine' >> ~/.ssh/authorized_keys) && chmod 600 ~/.ssh/authorized_keys"

    Write-Step -Message "Install public key on $remote (password prompt possible once)"
    & ssh @sshArgs $remote $remoteCmd
    if ($LASTEXITCODE -ne 0) {
        throw "SSH key install failed with exit $LASTEXITCODE"
    }

    Write-Step -Message "Verify key auth (BatchMode)"
    & ssh @sshArgs -o BatchMode=yes $remote "echo welcomebot-rpi-ssh-ok"
    if ($LASTEXITCODE -ne 0) {
        throw "Key auth still failing for $remote — check ~/.ssh permissions on the Pi."
    }
}

function Install-Mosquitto {
    param(
        [Parameter(Mandatory = $true)][string]$User,
        [Parameter(Mandatory = $true)][string]$TargetHost,
        [Parameter(Mandatory = $true)][string]$Port,
        [Parameter(Mandatory = $true)][string]$IdentityFile
    )

    $remote = "${User}@${TargetHost}"
    $sshArgs = @(
        "-p", $Port,
        "-o", "StrictHostKeyChecking=accept-new",
        "-o", "BatchMode=yes",
        "-i", $IdentityFile
    )
    # Single-line remote cmd avoids Windows CRLF breaking the remote shell.
    # Mosquitto 2.x defaults to localhost-only; Cam (USB/Wi-Fi) needs 0.0.0.0:1883.
    $remoteCmd = "set -e; if ! command -v mosquitto >/dev/null 2>&1; then sudo apt-get update && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y mosquitto mosquitto-clients; fi; printf '%s\n' 'listener 1883 0.0.0.0' 'allow_anonymous true' | sudo tee /etc/mosquitto/conf.d/welcomebot.conf >/dev/null; sudo systemctl enable mosquitto; sudo systemctl restart mosquitto; systemctl is-active --quiet mosquitto && echo welcomebot-mqtt-ok"

    Write-Step -Message "Install/enable Mosquitto on $remote"
    & ssh @sshArgs $remote $remoteCmd
    if ($LASTEXITCODE -ne 0) {
        throw "Mosquitto install failed with exit $LASTEXITCODE (sudo may need a passwordless rule)."
    }
}

Write-Step -Message "Target Pi ${RpiUser}@${RpiHost}:$SshPort"

if ($WhatIf) {
    Write-Host "WHATIF: ensure key $KeyPath"
    Write-Host "WHATIF: install pubkey on ${RpiUser}@${RpiHost}"
    if (-not $SkipMqtt) {
        Write-Host "WHATIF: apt install mosquitto + enable service"
    }
    exit 0
}

$portOpen = Test-TcpPortOpen -TargetHost $RpiHost -Port ([int]$SshPort)
if (-not $portOpen) {
    $ping = Test-Connection -ComputerName $RpiHost -Count 1 -Quiet -ErrorAction SilentlyContinue
    if ($ping) {
        throw @"
Host $RpiHost answers ping but TCP port $SshPort is closed.
SSH is almost certainly disabled on the Pi. Enable it, then retry:
  - Desktop: sudo raspi-config -> Interface Options -> SSH -> Enable
  - Or: sudo systemctl enable --now ssh
  - Headless image: place an empty file named 'ssh' on the boot partition, then reboot
"@
    }
    throw "TCP ${RpiHost}:${SshPort} is not reachable from this PC. Check Wi-Fi / cable / firewall."
}

Ensure-LocalEd25519Key -Path $KeyPath
$pubkeyLine = Get-PublicKeyLine -Path $PubPath
Install-AuthorizedKey -User $RpiUser -TargetHost $RpiHost -Port $SshPort -PubkeyLine $pubkeyLine -IdentityFile $KeyPath

if (-not $SkipMqtt) {
    Install-Mosquitto -User $RpiUser -TargetHost $RpiHost -Port $SshPort -IdentityFile $KeyPath
}

Write-Host "RPi setup OK" -ForegroundColor Green
Write-Host "SSH test: ssh -i `"$KeyPath`" -p $SshPort ${RpiUser}@${RpiHost}"
if (-not $SkipMqtt) {
    Write-Host "MQTT broker should listen on ${RpiHost}:1883 (default Mosquitto)."
}
