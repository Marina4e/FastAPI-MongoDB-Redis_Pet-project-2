$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -3 -m venv venv
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        python -m venv venv
    } else {
        throw "Python 3 не знайдено. Встанови Python і запусти setup_local.ps1 ще раз."
    }
}

$python = Resolve-Path ".\venv\Scripts\python.exe"

& $python -m pip install --upgrade pip
& $python -m pip install -r requirements.txt

if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
    Write-Host "Файл .env створено з .env.example"
}

Write-Host ""
Write-Host "Локальне середовище готове."
Write-Host "Найшвидший показ у браузері: .\start_demo.ps1"
Write-Host "Підняти стек без відкриття браузера: .\up.ps1"
Write-Host "Відкрити всі вікна браузера: .\open_browser.ps1"
Write-Host "Перевірити API та тести: .\dev_check.ps1"
Write-Host "Якщо після перейменування папки зламався venv: .\reset_venv.ps1"
