# Перевірка проєкту з розумінням коду

Цей файл допомагає перевірити весь проєкт крок за кроком: від найпростішого запуску до автоматичної браузерної перевірки через Playwright.

## 1. Загальна картина проєкту

У проєкті є кілька частин, і кожна має свою роль:

- `FastAPI` приймає HTTP-запити з браузера та Swagger.
- `MongoDB Atlas` зберігає завдання списку справ.
- `Redis` зберігає швидкий кеш.
- `RabbitMQ` приймає текстові завдання в чергу.
- `Celery` обробляє завдання для зображень.
- `Flower` показує стан Celery у браузері.
- `Dashboard` на `http://127.0.0.1:8000/dashboard` дає кнопки для ручної перевірки.
- `Playwright` може автоматично відкрити браузер і натиснути ці кнопки.

## 2. Основні файли та їхня роль

### `Dockerfile`

Роль: описує Python-образ для контейнерів `api`, `celery`, `flower`, `rabbitmq-consumer`.

Головний рядок:

```dockerfile
FROM python:3.12.10-slim
```

Результат: усередині Docker використовується Python `3.12.10`, як і у твоєму віртуальному середовищі.

Перевірка:

```powershell
docker compose exec -T api python --version
```

### `docker-compose.yml`

Роль: запускає всі сервіси разом.

Що дивитися в коді:

```yaml
services:
  api:
  celery:
  flower:
  rabbitmq-consumer:
  redis:
  rabbitmq:
```

Результат: однією командою підіймаються FastAPI, Celery, Flower, Redis, RabbitMQ та consumer.

Перевірка:

```powershell
.\up.ps1
docker compose ps
```

### `app/main.py`

Роль: створює FastAPI-застосунок і підключає маршрути.

Що дивитися:

```python
app.include_router(todo_router, prefix="/todos", tags=["Список завдань"])
app.include_router(rabbitmq_router, prefix="/rabbitmq", tags=["RabbitMQ"])
app.include_router(image_router, prefix="/images", tags=["Обробка зображень Celery"])
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")
```

Як це видно в роботі:

- `/todos/` працює для списку завдань;
- `/rabbitmq/send-task/` працює для RabbitMQ;
- `/images/process/` працює для зображень;
- `/static/app.js` віддає frontend JavaScript;
- `/media/samples/...` та `/media/processed/...` показують зображення.

Панель керування віддається тут:

```python
@app.get("/dashboard", include_in_schema=False)
async def dashboard():
    return FileResponse(STATIC_DIR / "index.html")
```

Результат: відкривається `http://127.0.0.1:8000/dashboard`.

### `app/static/index.html`

Роль: HTML-сторінка dashboard.

Що шукати:

```html
<form id="todoForm">
<form id="rabbitForm">
<form id="smallImageForm">
<form id="largeImageForm">
<input id="largeWatermarkText" value="MiBrend 2026" />
```

Результат у браузері:

- форма списку завдань;
- форма RabbitMQ;
- форма для малого зображення;
- форма для великого зображення;
- поле для тексту водяного знака.

### `app/static/app.js`

Роль: оживляє dashboard. Саме цей файл реагує на кліки.

Створення завдання:

```javascript
await requestJson("/todos/", {
  method: "POST",
  headers: jsonHeaders,
  body: JSON.stringify(payload),
});
```

RabbitMQ:

```javascript
await requestJson("/rabbitmq/send-task/", {
  method: "POST",
  headers: jsonHeaders,
  body: JSON.stringify({ task: document.getElementById("rabbitTask").value }),
});
```

Зображення:

```javascript
await requestJson("/images/process/", {
  method: "POST",
  headers: jsonHeaders,
  body: JSON.stringify(payload),
});
```

Результат: коли ти натискаєш кнопку в браузері, JavaScript надсилає запит у FastAPI.

### `app/image_routes.py`

Роль: приймає запити на обробку зображень і вирішує, в яку чергу відправити завдання.

Головна логіка:

```python
def classify_image_queue(image_size_kb: int) -> tuple[str, str]:
    if image_size_kb <= SMALL_IMAGE_MAX_KB:
        return "small", SMALL_IMAGE_QUEUE
    return "large", LARGE_IMAGE_QUEUE
```

Що це означає:

- якщо `Розмір у КБ` менший або дорівнює `1024`, завдання йде в `small_images`;
- якщо більший за `1024`, завдання йде в `large_images`.

Для великого зображення FastAPI передає текст водяного знака в Celery:

```python
if image_type == "large":
    args.append(payload.watermark_text)
```

### `parallel_image_processor/tasks.py`

Роль: Celery-завдання.

Мале зображення:

```python
def process_small_image(self, image_path: str) -> dict[str, str]:
    output_path = resize_image(image_path, size=(200, 200))
```

Результат: зображення зменшується.

Велике зображення:

```python
def process_large_image(self, image_path: str, watermark_text: str | None = None) -> dict[str, str]:
    watermark = watermark_text or IMAGE_WATERMARK_TEXT
    output_path = add_watermark(image_path, watermark=watermark)
```

Результат: до зображення додається водяний знак.

### `parallel_image_processor/utils.py`

Роль: реальна робота із зображеннями через Pillow.

Де визначається місце водяного знака:

```python
position = (
    max(margin, image.width - text_width - margin),
    max(margin, image.height - text_height - margin),
)
```

Це правий нижній кут.

Сам напис додається тут:

```python
draw.text(position, watermark, fill=(255, 255, 255, 230), font=font)
```

Результат з'являється в:

```text
media/processed/
```

## 3. Встановлення Playwright для Python

### Крок 1. Відкрий PowerShell у папці проєкту

```powershell
cd D:\VSCode_Python_Projects_26\FastAPI_Mongo_db_Pet_project_2_26
```

### Крок 2. Активуй віртуальне середовище

```powershell
.\venv\Scripts\activate
```

### Крок 3. Перевір Python

```powershell
python --version
```

Очікувано:

```text
Python 3.12.10
```

### Крок 4. Встанови Playwright

```powershell
pip install playwright
```

### Крок 5. Встанови Chromium для Playwright

```powershell
python -m playwright install chromium
```

Перевірка встановлення:

```powershell
python -c "from playwright.sync_api import sync_playwright; print('Playwright працює')"
```

## 4. Запуск проєкту

```powershell
.\up.ps1
docker compose ps
```

Після цього відкрий:

```text
http://127.0.0.1:8000/dashboard
```

## 5. Ручна перевірка dashboard

### Створення завдання

1. У полі `Назва` введи `Моє перше завдання з dashboard`.
2. У полі `Опис` введи `Перевірка FastAPI і MongoDB`.
3. Натисни `Створити завдання`.

Що відбувається:

- `app/static/app.js` надсилає `POST /todos/`;
- `app/routes.py` зберігає завдання в MongoDB;
- у dashboard з'являється новий запис.

### Перевірка RabbitMQ

1. У полі `Текст завдання` введи `Привіт із dashboard`.
2. Натисни `Надіслати в RabbitMQ`.

Що відбувається:

- `app/static/app.js` надсилає `POST /rabbitmq/send-task/`;
- `app/rabbitmq_routes.py` викликає producer;
- `producer/producer.py` публікує повідомлення в RabbitMQ;
- `consumer/worker.py` і `consumer/processor.py` обробляють його;
- результат зберігається в MongoDB collection `task_results`.

### Перевірка малого зображення

1. У блоці `Тестове зображення` вибери `small_landscape.jpg`.
2. Натисни `Використати для малого`.
3. Переконайся, що `Розмір у КБ` менший за `1024`.
4. Натисни `Надіслати мале зображення`.
5. Натискай `Перевірити статус`, поки не побачиш `SUCCESS`.

Що відбувається:

- FastAPI бачить маленький розмір;
- завдання йде в `small_images`;
- `parallel_image_processor/tasks.py` викликає `resize_image`;
- результат зберігається як `media/processed/small_landscape_small.jpg`.

### Перевірка великого зображення

1. У блоці `Тестове зображення` вибери `large_banner.jpg`.
2. Натисни `Використати для великого`.
3. Переконайся, що `Розмір у КБ` більший за `1024`, наприклад `2048`.
4. У полі `Текст водяного знака` введи `MiBrend 2026`.
5. Натисни `Надіслати велике зображення`.
6. Натискай `Перевірити статус`, поки не побачиш `SUCCESS`.

Що відбувається:

- FastAPI відправляє завдання в `large_images`;
- `process_large_image` передає текст у `add_watermark`;
- `parallel_image_processor/utils.py` малює водяний знак у правому нижньому куті;
- результат зберігається в `media/processed/large_banner_watermarked.jpg`.

## 6. Автоматична перевірка Playwright

Після запуску Docker виконай:

```powershell
python tests/browser_dashboard_check.py
```

Скрипт:

1. Відкриває `http://127.0.0.1:8000/dashboard`.
2. Перевіряє наявність кнопок.
3. Створює завдання.
4. Надсилає RabbitMQ-завдання.
5. Перевіряє мале зображення.
6. Перевіряє велике зображення з watermark `Playwright MiBrend 2026`.
7. Зберігає скриншот у `media/processed/playwright_dashboard_check.png`.

Очікуваний результат:

```text
Браузерна перевірка dashboard пройшла успішно.
Скриншот: media/processed/playwright_dashboard_check.png
```

## 7. Перевірка через Swagger

Відкрий:

```text
http://127.0.0.1:8000/docs
```

Перевір endpoints:

- `GET /` — базова перевірка API;
- `POST /todos/` — створити завдання;
- `GET /todos/` — список завдань;
- `POST /rabbitmq/send-task/` — відправити RabbitMQ-завдання;
- `GET /images/samples/` — список тестових зображень;
- `POST /images/process/` — відправити зображення в Celery;
- `GET /images/tasks/{task_id}` — перевірити Celery-завдання.

## 8. Як зупинити проєкт

```powershell
.\down.ps1
```

Або:

```powershell
docker compose down
```

## 9. Мінікарта: кнопка -> код -> результат

| Кнопка | Frontend | Backend | Черга/сервіс | Результат |
| --- | --- | --- | --- | --- |
| `Створити завдання` | `app/static/app.js` | `app/routes.py` | MongoDB | нове завдання в списку |
| `Надіслати в RabbitMQ` | `app/static/app.js` | `app/rabbitmq_routes.py` | RabbitMQ | текстове завдання обробляє consumer |
| `Надіслати мале зображення` | `app/static/app.js` | `app/image_routes.py` | `small_images` | зменшене зображення |
| `Надіслати велике зображення` | `app/static/app.js` | `app/image_routes.py` | `large_images` | зображення з водяним знаком |
| `Перевірити статус` | `app/static/app.js` | `app/image_routes.py` | Celery result backend | JSON-статус і preview |
