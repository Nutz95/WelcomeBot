#Requires -Version 5.1
<#
.SYNOPSIS
  Open an SSH session to the Raspberry Pi, or run a remote command / uploaded script.

.DESCRIPTION
  Uses WELCOMEBOT_RPI_HOST / WELCOMEBOT_RPI_USER from .env (overwrite) or process env.

.PARAMETER Upload
  Local file to scp into /tmp on the Pi, then execute.

.PARAMETER RemotePython
  When set with -Upload, run `python3 <uploaded>` instead of bash.

.PARAMETER Command
  Remote shell command string (preferred over remaining args on Windows PowerShell).

.PARAMETER RemoteCommand
  Extra args joined into a remote shell command when -Upload / -Command are not set.

  Examples:
    .\1_terminal2Rpi.ps1
    .\1_terminal2Rpi.ps1 -Command "hostname"
    .\1_terminal2Rpi.ps1 -Command "sudo apt-get install -y htop"
    .\1_terminal2Rpi.ps1 -Upload .\tools\probe.py -RemotePython
#>
param(
    [string]$Upload = "",
    [switch]$RemotePython,
    [string]$Command = "",
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$RemoteCommand = @()
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Lib = Join-Path $Root "scripts\common"

. (Join-Path $Lib "Import-DotEnv.ps1")
. (Join-Path $Lib "Write-Step.ps1")
. (Join-Path $Lib "Resolve-RpiSsh.ps1")
Import-DotEnv -Path (Join-Path $Root ".env") -Overwrite

$settings = Resolve-RpiSshSettings
$sshArgs = Get-RpiSshArgumentList -Settings $settings

if ($Upload) {
    if (-not (Test-Path -LiteralPath $Upload)) {
        throw "Upload file not found: $Upload"
    }
    $leaf = Split-Path -Leaf $Upload
    $remotePath = "/tmp/$leaf"
    Write-Step -Message "Upload $leaf -> $($settings.Remote):$remotePath"
    $scpArgs = @(
        "-P", $settings.Port,
        "-o", "StrictHostKeyChecking=accept-new",
        "-i", $settings.IdentityFile,
        $Upload,
        "$($settings.Remote):$remotePath"
    )
    & scp @scpArgs
    if ($LASTEXITCODE -ne 0) {
        throw "scp failed with exit $LASTEXITCODE"
    }
    if ($RemotePython) {
        $cmd = "python3 '$remotePath'"
        if ($RemoteCommand.Count -gt 0) {
            $cmd = "$cmd " + ($RemoteCommand -join " ")
        }
    } else {
        $cmd = "chmod +x '$remotePath' && '$remotePath'"
        if ($RemoteCommand.Count -gt 0) {
            $cmd = "$cmd " + ($RemoteCommand -join " ")
        }
    }
    Write-Step -Message "Remote exec: $cmd"
    & ssh @sshArgs $settings.Remote $cmd
    exit $LASTEXITCODE
}

if ($Command) {
    Write-Step -Message "Remote: $($settings.Remote) :: $Command"
    & ssh @sshArgs $settings.Remote $Command
    exit $LASTEXITCODE
}

if ($RemoteCommand.Count -gt 0) {
    $cmd = ($RemoteCommand -join " ")
    Write-Step -Message "Remote: $($settings.Remote) :: $cmd"
    & ssh @sshArgs $settings.Remote $cmd
    exit $LASTEXITCODE
}

Write-Step -Message "Interactive SSH $($settings.Remote)"
& ssh @sshArgs $settings.Remote
exit $LASTEXITCODE
