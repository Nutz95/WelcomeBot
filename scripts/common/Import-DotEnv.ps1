#Requires -Version 5.1
# Dot-source this file, then call Import-DotEnv -Path <file>.

function Import-DotEnv {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [switch]$Overwrite
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        return
    }

    Get-Content -LiteralPath $Path | ForEach-Object {
        $line = $_.Trim()
        if ($line -eq "" -or $line.StartsWith("#")) {
            return
        }
        $parts = $line.Split("=", 2)
        if ($parts.Count -ne 2) {
            return
        }
        $name = $parts[0].Trim()
        $value = $parts[1].Trim().Trim('"').Trim("'")
        if (-not $name) {
            return
        }
        if (-not $Overwrite) {
            if (-not [string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable($name))) {
                return
            }
        }
        [Environment]::SetEnvironmentVariable($name, $value, "Process")
    }
}
