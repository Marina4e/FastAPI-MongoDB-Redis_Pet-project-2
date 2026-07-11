$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (Test-Path ".\venv") {
    Remove-Item ".\venv" -Recurse -Force
}

.\setup_local.ps1
