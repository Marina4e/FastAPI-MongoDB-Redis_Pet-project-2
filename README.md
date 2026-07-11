# FastAPI Portfolio Dashboard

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

Цей репозиторій зручніше перевіряти як готовий browser demo. Якщо ви відкриваєте проєкт для рев'ю, скористайтеся коротким сценарієм нижче.

## Що демонструє проєкт

- CRUD для задач на `FastAPI + MongoDB`
- кешування через `Redis`
- чергу повідомлень `RabbitMQ`
- `Celery` для `small` і `large` image tasks
- dashboard для перевірки backend без ручного JSON
- історію обробки зображень у `MongoDB`
- `CI` через `GitHub Actions`
- готовність до deploy на `Render`

## Швидкий старт для рев'ю

1. Відкрийте `Docker Desktop`.
2. У `VS Code Terminal` виконайте:

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

3. Якщо браузер не відкрився автоматично, відкрийте:

```text
http://127.0.0.1:8000/dashboard
```

4. Якщо хочете побачити всі сторінки проєкту, виконайте:

```powershell
.\open_browser.ps1
```

5. Після перевірки зупиніть стек:

```powershell
.\down.ps1
```

`setup_local.ps1` автоматично створює `.env` з `.env.example`, тому для локального demo нічого вручну заповнювати не потрібно.

## Основні команди

| Команда | Для чого |
| --- | --- |
| `.\setup_local.ps1` | Створює `venv`, ставить залежності, копіює `.env.example` в `.env` |
| `.\start_demo.ps1` | Підіймає Docker-стек і відкриває dashboard |
| `.\up.ps1` | Підіймає стек без відкриття браузера |
| `.\open_browser.ps1` | Відкриває dashboard, Swagger, Health, Flower, RabbitMQ UI і Mongo Browser |
| `.\smoke_test.ps1` | Робить швидку end-to-end перевірку API, RabbitMQ, Celery і metrics |
| `.\dev_check.ps1` | Запускає `ruff` і `pytest` |
| `.\down.ps1` | Зупиняє Docker-стек |

## Сценарій перевірки

1. Відкрийте `Dashboard` і переконайтеся, що саме він працює як головна browser entry point для проєкту.
2. У блоці `Завдання MongoDB` створіть задачу і перевірте пошук, фільтрацію, редагування, завершення, повернення в роботу і видалення.
3. У блоці `Текстове завдання RabbitMQ` натисніть `Send to RabbitMQ` і перевірте, що UI отримує коректну відповідь від broker/consumer.
4. У блоці `Обробка зображень Celery` завантажте власне фото і переконайтеся, що воно з'являється в `uploadResult` та стає активним для обох черг.
5. Натисніть `Send small image`, а потім `Check status`, і перевірте preview результату та новий запис в `Історія обробки зображень`.
6. Натисніть `Send large image` і перевірте окрему чергу для watermark flow та новий запис в історії.
7. Відкрийте `Swagger`, `Health`, `Metrics`, `Flower`, `RabbitMQ UI`, `Mongo Browser` і перевірте, що dashboard пов'язує frontend із сервісами спостереження.

## Що відкрити в браузері

| Сторінка | URL | Що подивитися |
| --- | --- | --- |
| Dashboard | `http://127.0.0.1:8000/dashboard` | Основний сценарій перевірки |
| Root URL | `http://127.0.0.1:8000/` | Redirect на dashboard |
| Swagger | `http://127.0.0.1:8000/docs` | Ручна перевірка API |
| Health | `http://127.0.0.1:8000/health` | `mongodb`, `redis`, `rabbitmq` |
| Metrics | `http://127.0.0.1:8000/metrics` | Prometheus metrics |
| Flower | `http://127.0.0.1:5555` | Celery tasks і worker |
| RabbitMQ UI | `http://127.0.0.1:15672` | Черги, broker, `guest / guest` |
| Mongo Browser | `http://127.0.0.1:8081/db/todo_db/todos` | Збережені задачі і image history |

## Що можна сказати після перевірки

- Проєкт має зрозумілий dashboard для демонстрації backend-функцій.
- `MongoDB`, `Redis`, `RabbitMQ` і `Celery` реально беруть участь у сценарії, а не лише підключені формально.
- Обробка зображень проходить через окремі черги і повертає видимий результат у browser UI.
- Репозиторій готовий до технічної перевірки через `CI`, `pytest`, `ruff` і browser smoke flow.

## Нотатка про deploy

Для локальної перевірки достатньо `.env.example`. Для `Render` кореневий URL відкриває dashboard. Якщо потрібне постійне збереження фото після redeploy, потрібно окремо задати `OBJECT_STORAGE_MODE=cloudinary`, `CLOUDINARY_URL` і `CLOUDINARY_FOLDER`.

Якщо `Render` не підходить, безкоштовний найближчий варіант для цього стеку: [docs/guide/04_northflank_free.md](docs/guide/04_northflank_free.md)

## Render: мінімум ускладнень

1. Запушіть репозиторій на `GitHub`.
2. Підготуйте 5 зовнішніх змінних, без яких цей стек не стартує:
`MONGO_URL`, `REDIS_URL`, `RABBITMQ_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`.
3. Якщо хочете зберігати фото після redeploy, підготуйте ще:
`OBJECT_STORAGE_MODE=cloudinary`, `CLOUDINARY_URL`, `CLOUDINARY_FOLDER`.
4. Відкрийте `Render Dashboard` → `New` → `Blueprint`.
5. Підключіть GitHub-репозиторій і виберіть гілку `main`.
6. Переконайтеся, що `Blueprint Path` вказує на `render.yaml`.
7. Render покаже ресурси з файлу: dashboard web service, Flower web service, Celery worker і RabbitMQ consumer.
8. Заповніть секретні env-змінні в environment group `fastapi-portfolio-shared`.
9. Якщо ви хочете показувати тільки dashboard, залиште `FLOWER_UI_URL`, `RABBITMQ_UI_URL` і `MONGO_EXPRESS_URL` порожніми.
10. Натисніть `Deploy Blueprint` і дочекайтеся статусу `Live` для web service та `Started` для workers.
11. Відкрийте публічний URL dashboard service. Кореневий URL автоматично переведе на `/dashboard`.
12. Перевірте після deploy:
`/health`, створення однієї задачі, `Send to RabbitMQ`, `Send small image`, `Check status`.

Найпростіший сценарій для першого deploy: не робити інфраструктурні кнопки публічними і не вмикати Cloudinary, поки не перевірите базовий flow. Після цього можна окремо додати `CLOUDINARY_URL`.

Детальніше: [docs/guide/03_render_dashboard.md](docs/guide/03_render_dashboard.md)

## Скриншоти

<table>
  <tr>
    <td align="center"><img src="docs/images/dashboard-preview.png" width="250" alt="Dashboard preview" /><br><sub>Dashboard: головний екран проєкту</sub></td>
    <td align="center"><img src="docs/images/review-dashboard-top.png" width="250" alt="Dashboard top area" /><br><sub>Верхня панель з сервісними посиланнями</sub></td>
    <td align="center"><img src="docs/images/review-task-cards.png" width="250" alt="Task cards in dashboard" /><br><sub>Картки задач з діями create/edit/delete</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/review-image-panel.png" width="250" alt="Image panel before upload" /><br><sub>Image panel до завантаження файлу</sub></td>
    <td align="center"><img src="docs/images/review-uploaded-image.png" width="250" alt="Uploaded image response" /><br><sub>Відповідь після upload нового фото</sub></td>
    <td align="center"><img src="docs/images/review-image-preview.png" width="250" alt="Selected image preview" /><br><sub>Вибране фото перед відправкою в чергу</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/review-image-pending.png" width="250" alt="Pending image task" /><br><sub>Small image task у статусі pending</sub></td>
    <td align="center"><img src="docs/images/review-image-history.png" width="250" alt="Image history cards" /><br><sub>Історія image jobs із MongoDB</sub></td>
    <td align="center"><img src="docs/images/review-image-success.png" width="250" alt="Successful processed image" /><br><sub>Готовий результат після обробки</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/swagger-root.png" width="250" alt="Swagger root" /><br><sub>Swagger: базові маршрути</sub></td>
    <td align="center"><img src="docs/images/swagger-post.png" width="250" alt="Swagger create task" /><br><sub>Swagger: створення задачі</sub></td>
    <td align="center"><img src="docs/images/swagger-get-all.png" width="250" alt="Swagger get all tasks" /><br><sub>Swagger: список задач</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/swagger-delete.png" width="250" alt="Swagger delete task" /><br><sub>Swagger: видалення задачі</sub></td>
    <td align="center"><img src="docs/images/atlas-data-explorer.png" width="250" alt="MongoDB Atlas Data Explorer" /><br><sub>MongoDB Atlas Data Explorer</sub></td>
  </tr>
</table>
