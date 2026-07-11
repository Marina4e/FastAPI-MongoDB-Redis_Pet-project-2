# Project commands

This file is intended for both a regular user and a developer on Windows.

## Fastest demo start

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

What it does:

- creates or updates `venv`;
- installs dependencies;
- creates `.env` if it does not exist yet;
- starts the Docker stack;
- opens the browser `dashboard`.

## Commands for a user

### Setup

```powershell
.\setup_local.ps1
```

### Start the demo

```powershell
.\start_demo.ps1
```

### Start the stack without opening the browser

```powershell
.\up.ps1
```

### Open all browser pages

```powershell
.\open_browser.ps1
```

### Automated smoke check

```powershell
.\smoke_test.ps1
```

### Stop everything

```powershell
.\down.ps1
```

## Commands for a developer

### Check code and tests

```powershell
.\dev_check.ps1
```

### Rebuild `venv`

```powershell
.\reset_venv.ps1
```

### Run the API locally through Python

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Run pytest directly

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

### Run ruff directly

```powershell
.\venv\Scripts\python.exe -m ruff check .
```

## All browser pages

### Dashboard

```text
http://127.0.0.1:8000/dashboard
```

### Swagger UI

```text
http://127.0.0.1:8000/docs
```

### Root API

```text
http://127.0.0.1:8000/
```

### Health

```text
http://127.0.0.1:8000/health
```

### Metrics

```text
http://127.0.0.1:8000/metrics
```

### Flower

```text
http://127.0.0.1:5555
```

### RabbitMQ UI

```text
http://127.0.0.1:15672
```

Login and password:

```text
guest / guest
```

### Mongo Browser

```text
http://127.0.0.1:8081/db/todo_db/todos
```

### MongoDB Atlas Data Explorer

Through the `MongoDB Atlas` website:

1. `Browse Collections`
2. `todo_db`
3. `todos`

## If you saw the old errors

### `uvicorn` stopped working after renaming the folder

```powershell
.\reset_venv.ps1
```

### You only need to stop the whole stack

```powershell
.\down.ps1
```
