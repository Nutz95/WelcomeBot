#Requires -Version 5.1
# Dot-source this file, then call Resolve-WelcomeBotVenv -RepoRoot <path>.

function Resolve-WelcomeBotVenv {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepoRoot
    )

    $python = Join-Path $RepoRoot ".venv\Scripts\python.exe"
    if (-not (Test-Path -LiteralPath $python)) {
        throw "Missing venv at .venv. Run .\0_setup.ps1 first."
    }
    return $python
}
