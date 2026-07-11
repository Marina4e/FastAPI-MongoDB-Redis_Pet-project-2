# FastAPI + MongoDB + Redis + RabbitMQ + Celery Portfolio Project

[![CI](https://github.com/Marina4e/fast-api-mongodb-redis_pet-project-2/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Marina4e/fast-api-mongodb-redis_pet-project-2/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?logo=redis&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-FF6600?logo=rabbitmq&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?logo=celery&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?logo=render&logoColor=000000)
![Cloudinary](https://img.shields.io/badge/Cloudinary-3448C5?logo=cloudinary&logoColor=white)

Українська копія: [README_UA.md](README_UA.md)  
English version: [README_EN.md](README_EN.md)

Це навчальний backend-проєкт, у якому зібрано:

- CRUD API для завдань;
- кешування через `Redis`;
- чергу повідомлень `RabbitMQ`;
- обробку зображень через `Celery`;
- публічний browser dashboard;
- Swagger для перевірки API;
- `Flower`, `RabbitMQ UI` та `Mongo Browser` для візуальної перевірки сервісів.

## Найшвидший запуск для користувача

Для локального demo не потрібно вручну редагувати `.env`, якщо ти запускаєш повний Docker-стек.

1. Запусти `Docker Desktop`
2. Виконай:

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

Після цього відкриється головне demo-вікно:

```text
http://127.0.0.1:8000/dashboard
```

Щоб відкрити всі основні сторінки в браузері:

```powershell
.\open_browser.ps1
```

Щоб зупинити проєкт:

```powershell
.\down.ps1
```

## Як викласти саме dashboard на Render

Поточний застосунок налаштований так, щоб публічний root URL відкривав саме dashboard.

Тобто після deploy викладачу можна давати звичайне посилання сервісу Render:

```text
https://<your-render-service>.onrender.com/
```

І воно одразу відкриє:

```text
/dashboard
```

### Порядок deploy

1. Запушити репозиторій на GitHub
2. Створити в Render новий `Blueprint` або імпортувати репозиторій з `render.yaml`
   Публічний web service у файлі вже названий `fastapi-portfolio-dashboard`
3. Заповнити обов'язкові env-змінні:

```text
MONGO_URL
REDIS_URL
RABBITMQ_URL
CELERY_BROKER_URL
CELERY_RESULT_BACKEND
```

4. Якщо потрібне зовнішнє збереження фото, додати:

```text
OBJECT_STORAGE_MODE=cloudinary
CLOUDINARY_URL=cloudinary://<api_key>:<api_secret>@<cloud_name>
CLOUDINARY_FOLDER=fastapi-portfolio
```

5. Якщо на публічному Render-сайті потрібен тільки dashboard, а не інфраструктурні кнопки, залишити ці env порожніми:

```text
RABBITMQ_UI_URL=
MONGO_EXPRESS_URL=
```

6. Для `Flower` є два варіанти:

- або підняти окремий публічний сервіс `fastapi-portfolio-flower` і записати його URL у `FLOWER_UI_URL`
- або теж залишити `FLOWER_UI_URL=` порожнім, якщо хочеш показувати тільки dashboard

7. Після deploy відкрити root URL Render і перевірити dashboard у браузері

Детальна інструкція: [docs/guide/03_render_dashboard.md](docs/guide/03_render_dashboard.md)

## Що саме побачить користувач

### 1. Dashboard

Адреса:

```text
http://127.0.0.1:8000/
```

Як відкрити:

- `.\start_demo.ps1`
- або `.\up.ps1`, а потім вручну відкрити адресу

Що тут можна зробити:

- створити нове завдання;
- шукати завдання;
- фільтрувати завдання за статусом;
- редагувати завдання;
- позначати завдання виконаним;
- повертати виконане завдання назад у роботу;
- видаляти завдання;
- відправляти текстову задачу в `RabbitMQ`;
- завантажувати нове зображення;
- брати demo-зображення з бібліотеки;
- відправляти small image task;
- відправляти large image task з водяним знаком;
- перевіряти статус Celery-задачі;
- переглядати історію обробки зображень.

Верхні кнопки dashboard відкривають:

- `Swagger`
- `Health`
- `Metrics`
- `Flower`
- `RabbitMQ UI`
- `Mongo Browser`

На Render частина цих кнопок може бути автоматично прихована, якщо відповідні URL не задані в env.

### 2. Swagger UI

Адреса:

```text
http://127.0.0.1:8000/docs
```

Як відкрити:

- `.\open_browser.ps1`
- або вручну після запуску `.\up.ps1`

Що тут перевіряти найшвидше:

- `GET /api`
- `POST /todos/`
- `GET /todos/`
- `DELETE /todos/{task_id}`
- `POST /rabbitmq/send-task/`
- `POST /images/process/`

### 3. Кореневий маршрут

Адреса:

```text
http://127.0.0.1:8000/
```

Що тут видно:

- редирект на dashboard

### 4. Службовий JSON-маршрут

Адреса:

```text
http://127.0.0.1:8000/api
```

Що тут видно:

- JSON з посиланнями на dashboard, docs, health, metrics, flower, rabbitmq і database browser

### 4. Health

Адреса:

```text
http://127.0.0.1:8000/health
```

Що тут видно:

- стан `mongodb`
- стан `redis`
- стан `rabbitmq`

### 5. Flower

Адреса:

```text
http://127.0.0.1:5555
```

Що тут видно:

- Celery worker
- активні задачі
- завершені задачі

### 6. RabbitMQ UI

Адреса:

```text
http://127.0.0.1:15672
```

Логін і пароль:

```text
guest / guest
```

Що тут видно:

- черги RabbitMQ
- стан брокера

### 7. Mongo Browser

Адреса:

```text
http://127.0.0.1:8081/db/todo_db/todos
```

Що тут видно:

- локальну колекцію `todos`
- документи, створені через dashboard або Swagger

### 8. MongoDB Atlas Data Explorer

Це не локальна сторінка, а хмарна перевірка.

Як дістатися:

1. Увійди в `MongoDB Atlas`
2. Відкрий кластер
3. Натисни `Browse Collections`
4. Відкрий базу `todo_db`
5. Відкрий колекцію `todos`

Скриншот нижче показує саме цей сценарій.

## Найшвидший сценарій показу викладачу

1. Запусти:

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

2. На dashboard:

- створи нове завдання;
- натисни `Оновити список`;
- познач завдання виконаним або видали його;
- у блоці RabbitMQ натисни `Надіслати в RabbitMQ`;
- у блоці Celery натисни `У small queue` або `У large queue`;
- натисни `Перевірити статус`.

3. За потреби відкрий Swagger:

```text
http://127.0.0.1:8000/docs
```

4. Для автоматичної технічної перевірки виконай:

```powershell
.\smoke_test.ps1
```

## Основні команди

### Для користувача

Підготовка:

```powershell
.\setup_local.ps1
```

Запуск повного demo:

```powershell
.\start_demo.ps1
```

Запуск стеку без відкриття браузера:

```powershell
.\up.ps1
```

Відкрити всі сторінки в браузері:

```powershell
.\open_browser.ps1
```

Автоматична перевірка:

```powershell
.\smoke_test.ps1
```

Зупинка:

```powershell
.\down.ps1
```

### Для розробника

Лінтер і тести:

```powershell
.\dev_check.ps1
```

Відновити `venv` після перейменування папки:

```powershell
.\reset_venv.ps1
```

Локальний API без `uvicorn.exe`:

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## Чому були помилки запуску

У попередньому запуску були дві головні проблеми:

- старі жорсткі імена контейнерів у `docker-compose.yml`;
- зламаний `uvicorn.exe` після перейменування або переносу папки проєкту.

Що вже виправлено в цьому проєкті:

- прибрано `container_name` з `docker-compose.yml`;
- запуск API переведено на `python -m uvicorn`;
- додано `reset_venv.ps1`;
- додано `open_browser.ps1` і `dev_check.ps1`;
- переписано README і команди під реальні Windows-сценарії.

## Якщо знову бачиш помилки

### 1. Docker не стартує

Перевір:

- що відкритий `Docker Desktop`;
- що вільні порти `8000`, `5555`, `15672`, `8081`;
- що попередній стек зупинено командою `.\down.ps1`.

### 2. Після перейменування папки не працює `uvicorn`

Запусти:

```powershell
.\reset_venv.ps1
```

### 3. Потрібно просто швидко перевірити, що все живе

Запусти:

```powershell
.\smoke_test.ps1
```

## Скриншоти

### Dashboard

Локальна браузерна панель керування проєктом.

![Dashboard preview](docs/images/dashboard-preview.png)

### Swagger: кореневий маршрут

![Swagger root route](docs/images/swagger-root.png)

### Swagger: створення завдання

![Swagger POST todo](docs/images/swagger-post.png)

### Swagger: список завдань

![Swagger GET all todos](docs/images/swagger-get-all.png)

### Swagger: видалення завдання

![Swagger DELETE todo](docs/images/swagger-delete.png)

### MongoDB Atlas Data Explorer

![MongoDB Atlas Data Explorer](docs/images/atlas-data-explorer.png)

## Окремі файли з командами

- українська версія: [docs/COMMANDS.md](docs/COMMANDS.md)
- українська копія: [docs/COMMANDS_UA.md](docs/COMMANDS_UA.md)
- english version: [docs/COMMANDS_EN.md](docs/COMMANDS_EN.md)
