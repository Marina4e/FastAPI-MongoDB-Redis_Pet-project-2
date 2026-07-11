$ErrorActionPreference = "Stop"

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    python -m venv venv
}

$python = Resolve-Path ".\venv\Scripts\python.exe"

& $python -m pip install --upgrade pip
& $python -m pip install -r requirements.txt

if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
}

Write-Host ""
Write-Host "Локальне середовище готове."
Write-Host "1. Повний стек у Docker: .\up.ps1"
Write-Host "2. Тести: .\venv\Scripts\python.exe -m pytest -q"
Write-Host "3. Локальний API без Docker: .\venv\Scripts\python.exe -m uvicorn app.main:app --reload"
