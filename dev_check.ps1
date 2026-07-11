$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    throw "venv не знайдено. Спочатку запусти .\setup_local.ps1"
}

$python = Resolve-Path ".\venv\Scripts\python.exe"

& $python -m ruff check .
& $python -m pytest -q
