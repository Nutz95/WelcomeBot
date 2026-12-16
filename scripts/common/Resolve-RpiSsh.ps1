#Requires -Version 5.1
# Dot-source after Import-DotEnv. Exposes Resolve-RpiSshSettings.

function Resolve-RpiSshSettings {
    <#
    .SYNOPSIS
      Read Pi SSH connection settings from process environment.
    #>
    $hostName = $env:WELCOMEBOT_RPI_HOST
    $userName = $env:WELCOMEBOT_RPI_USER
    $port = $env:WELCOMEBOT_RPI_SSH_PORT
    if (-not $port) {
        $port = "22"
    }
    $keyPath = $env:WELCOMEBOT_SSH_KEY_PATH
    if (-not $keyPath) {
        $keyPath = Join-Path $env:USERPROFILE ".ssh\id_ed25519"
    }
    if (-not $hostName) {
        throw "Set WELCOMEBOT_RPI_HOST (env or .env)."
    }
    if (-not $userName) {
        throw "Set WELCOMEBOT_RPI_USER (env or .env)."
    }
    return [pscustomobject]@{
        Host         = $hostName
        User         = $userName
        Port         = $port
        IdentityFile = $keyPath
        Remote       = "${userName}@${hostName}"
    }
}

function Get-RpiSshArgumentList {
    <#
    .SYNOPSIS
      Build common ssh/scp argument list for the Pi connection.
    #>
    param(
        [Parameter(Mandatory = $true)]$Settings,
        [switch]$BatchMode
    )
    $args = @(
        "-p", $Settings.Port,
        "-o", "StrictHostKeyChecking=accept-new",
        "-i", $Settings.IdentityFile
    )
    if ($BatchMode) {
        $args += @("-o", "BatchMode=yes")
    }
    return $args
}
