# Швидкий локальний старт

## Варіант 1. Найпростіший запуск

### Команда

```cmd
start_demo.cmd
```

### Що робить

- створює `.env`, якщо його ще немає
- піднімає Docker-стек
- чекає запуску API
- відкриває `dashboard` у браузері

## Варіант 2. Покроковий запуск

### Крок 1. Скопіювати environment

```powershell
Copy-Item .env.example .env
```

### Крок 2. Підняти контейнери

```powershell
.\up.ps1
```

### Крок 3. Відкрити dashboard

```text
http://127.0.0.1:8000/dashboard
```

## Основні посилання

- Dashboard: `http://127.0.0.1:8000/dashboard`
- Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`
- Metrics: `http://127.0.0.1:8000/metrics`
- Flower: `http://127.0.0.1:5555`
- RabbitMQ UI: `http://127.0.0.1:15672`
- Mongo Browser: `http://127.0.0.1:8081/db/todo_db/todos`

## Перевірка роботи

### Smoke test

```powershell
.\smoke_test.ps1
```

### Автотести

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

### Лінтер

```powershell
.\venv\Scripts\python.exe -m ruff check .
```

## Зупинка проєкту

```powershell
.\down.ps1
```
