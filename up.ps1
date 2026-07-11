$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Test-Path ".\.env")) {
    Copy-Item ".\.env.example" ".\.env"
}

docker compose up -d --build --remove-orphans

$healthUrl = "http://127.0.0.1:8000/health"
$deadline = (Get-Date).AddMinutes(2)
$healthy = $false

while ((Get-Date) -lt $deadline) {
    try {
        $health = Invoke-RestMethod -Uri $healthUrl -TimeoutSec 5
        if ($health.status -in @("ok", "degraded")) {
            $healthy = $true
            break
        }
    } catch {
        Start-Sleep -Seconds 2
    }
}

docker compose ps

Write-Host ""
if ($healthy) {
    Write-Host "Стек запущено."
} else {
    Write-Host "Контейнери стартували, але health endpoint ще не відповів."
}

Write-Host "Dashboard:      http://127.0.0.1:8000/dashboard"
Write-Host "Swagger:        http://127.0.0.1:8000/docs"
Write-Host "Root:           http://127.0.0.1:8000/"
Write-Host "Health:         http://127.0.0.1:8000/health"
Write-Host "Metrics:        http://127.0.0.1:8000/metrics"
Write-Host "Flower:         http://127.0.0.1:5555"
Write-Host "RabbitMQ UI:    http://127.0.0.1:15672"
Write-Host "Mongo Browser:  http://127.0.0.1:8081/db/todo_db/todos"
Write-Host "RabbitMQ login: guest / guest"
