# Команди проєкту

Цей файл призначений для звичайного користувача і розробника на Windows.

## Найшвидший demo-запуск

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

Що це зробить:

- створить або оновить `venv`;
- встановить залежності;
- створить `.env`, якщо його ще немає;
- підніме Docker-стек;
- відкриє `dashboard` у браузері.

## Команди для користувача

### Підготовка

```powershell
.\setup_local.ps1
```

### Запуск demo

```powershell
.\start_demo.ps1
```

### Запуск стеку без браузера

```powershell
.\up.ps1
```

### Відкрити всі браузерні сторінки

```powershell
.\open_browser.ps1
```

### Автоматична перевірка роботи

```powershell
.\smoke_test.ps1
```

### Зупинка

```powershell
.\down.ps1
```

## Команди для розробника

### Перевірити код і тести

```powershell
.\dev_check.ps1
```

### Перевидати `venv`

```powershell
.\reset_venv.ps1
```

### Запустити API локально через Python

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### Запустити pytest напряму

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

### Запустити ruff напряму

```powershell
.\venv\Scripts\python.exe -m ruff check .
```

## Усі браузерні сторінки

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

Логін і пароль:

```text
guest / guest
```

### Mongo Browser

```text
http://127.0.0.1:8081/db/todo_db/todos
```

### MongoDB Atlas Data Explorer

Через сайт `MongoDB Atlas`:

1. `Browse Collections`
2. `todo_db`
3. `todos`

## Якщо були старі помилки

### Після перейменування папки не працює `uvicorn`

```powershell
.\reset_venv.ps1
```

### Треба просто зупинити весь стек

```powershell
.\down.ps1
```
