#Requires -Version 5.1
# Dot-source this file, then call Write-Step -Message <text>.

function Write-Step {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Message
    )

    Write-Host "==> $Message" -ForegroundColor Cyan
}
