param(
    [string]$BaseUrl = "http://127.0.0.1:8000"
)

$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

function Wait-ForEndpoint {
    param(
        [string]$Url,
        [int]$Attempts = 20
    )

    for ($attempt = 1; $attempt -le $Attempts; $attempt++) {
        try {
            return Invoke-RestMethod -Uri $Url -TimeoutSec 5
        } catch {
            if ($attempt -eq $Attempts) {
                throw
            }
            Start-Sleep -Seconds 2
        }
    }
}

Write-Host "Перевірка health..."
$health = Wait-ForEndpoint -Url "$BaseUrl/health"
$health | ConvertTo-Json -Depth 5

Write-Host ""
Write-Host "Створення demo todo..."
$todoBody = @{
    title = "Portfolio smoke test"
    description = "Створено автоматично через smoke_test.ps1"
    is_completed = $false
} | ConvertTo-Json

$todo = Invoke-RestMethod -Method POST -Uri "$BaseUrl/todos/" -ContentType "application/json" -Body $todoBody
$todo | ConvertTo-Json -Depth 5

Write-Host ""
Write-Host "Отримання бібліотеки зображень..."
$gallery = Invoke-RestMethod -Uri "$BaseUrl/images/library/"
$gallery | ConvertTo-Json -Depth 5

$smallImage = $gallery | Where-Object { $_.image_path -eq "samples/small_landscape.jpg" } | Select-Object -First 1
if (-not $smallImage) {
    $smallImage = $gallery | Where-Object { $_.origin -eq "sample" } | Select-Object -First 1
}
if (-not $smallImage) {
    throw "Не знайдено жодного demo-зображення в media/samples."
}

Write-Host ""
Write-Host "Публікація RabbitMQ задачі..."
$rabbitBody = @{ task = "RabbitMQ smoke task" } | ConvertTo-Json
$rabbitResult = Invoke-RestMethod -Method POST -Uri "$BaseUrl/rabbitmq/send-task/" -ContentType "application/json" -Body $rabbitBody
$rabbitResult | ConvertTo-Json -Depth 5

Write-Host ""
Write-Host "Публікація Celery задачі для малого зображення..."
$imageBody = @{
    image_path = $smallImage.image_path
    processing_mode = "small"
} | ConvertTo-Json

$imageTask = Invoke-RestMethod -Method POST -Uri "$BaseUrl/images/process/" -ContentType "application/json" -Body $imageBody
$imageTask | ConvertTo-Json -Depth 5

Write-Host ""
Write-Host "Очікування результату Celery..."
$status = $null
for ($attempt = 0; $attempt -lt 15; $attempt++) {
    Start-Sleep -Seconds 1
    $status = Invoke-RestMethod -Uri "$BaseUrl/images/tasks/$($imageTask.task_id)"
    if ($status.state -eq "SUCCESS") {
        break
    }
}

$status | ConvertTo-Json -Depth 5

Write-Host ""
Write-Host "Читання історії обробки зображень..."
$history = Invoke-RestMethod -Uri "$BaseUrl/images/history/?limit=3"
$history | ConvertTo-Json -Depth 6

Write-Host ""
Write-Host "Читання metrics..."
$metrics = Invoke-WebRequest -Uri "$BaseUrl/metrics"
$metrics.Content.Split("`n") | Select-Object -First 6

Write-Host ""
Write-Host "Smoke test завершено."
