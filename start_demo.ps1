$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Write-Host "Підготовка demo-стеку..."

if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
}

.\up.ps1

Write-Host ""
Write-Host "Відкриваю dashboard у браузері..."
Start-Process "http://127.0.0.1:8000/dashboard"
Write-Host "Для Swagger, Health, Flower, RabbitMQ UI та Mongo Browser запусти .\open_browser.ps1"
