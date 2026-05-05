# Проверка проекта с пониманием кода

Этот файл помогает проверить проект шаг за шагом: от самого простого запуска до браузерной проверки dashboard через Playwright.

## 1. Самая простая картина проекта

Проект состоит из нескольких частей:

- `FastAPI` принимает HTTP-запросы из браузера и Swagger.
- `MongoDB Atlas` хранит To-Do задачи.
- `Redis` хранит быстрый кэш.
- `RabbitMQ` принимает текстовые задачи в очередь.
- `Celery` берёт задачи обработки картинок из RabbitMQ.
- `Flower` показывает Celery-задачи в браузере.
- `Dashboard` на `http://127.0.0.1:8000/dashboard` даёт кнопки для ручной проверки.
- `Playwright` может сам открыть браузер и нажать эти кнопки за тебя.

## 2. Главные файлы и их роль

### `Dockerfile`

Роль: описывает Python-образ для контейнеров `api`, `celery`, `flower`, `rabbitmq-consumer`.

Главная строка:

```dockerfile
FROM python:3.12.10-slim
```

Результат: внутри Docker будет Python `3.12.10`, как в твоём виртуальном окружении.

Проверка:

```powershell
docker compose exec -T api python --version
```

Ожидаемый результат:

```text
Python 3.12.10
```

### `docker-compose.yml`

Роль: запускает все сервисы вместе.

Что смотреть в коде:

```yaml
services:
  api:
  celery:
  flower:
  rabbitmq-consumer:
  redis:
  rabbitmq:
```

Результат: одной командой поднимаются FastAPI, Celery, Flower, Redis, RabbitMQ и consumer.

Проверка:

```powershell
.\up.ps1
docker compose ps
```

### `app/main.py`

Роль: создаёт FastAPI-приложение и подключает роуты.

Что смотреть:

```python
app.include_router(todo_router, prefix="/todos", tags=["To-Do List"])
app.include_router(rabbitmq_router, prefix="/rabbitmq", tags=["RabbitMQ"])
app.include_router(image_router, prefix="/images", tags=["Celery Image Processor"])
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")
```

Как это проявляется в браузере:

- `/todos/` работает для To-Do.
- `/rabbitmq/send-task/` работает для RabbitMQ.
- `/images/process/` работает для картинок.
- `/static/app.js` отдаёт frontend JavaScript.
- `/media/samples/...` и `/media/processed/...` показывают картинки.

Dashboard отдаётся здесь:

```python
@app.get("/dashboard", include_in_schema=False)
async def dashboard():
    return FileResponse(STATIC_DIR / "index.html")
```

Результат: открывается `http://127.0.0.1:8000/dashboard`.

### `app/static/index.html`

Роль: HTML-страница dashboard.

Что искать:

```html
<form id="todoForm">
<form id="rabbitForm">
<form id="smallImageForm">
<form id="largeImageForm">
<input id="largeWatermarkText" value="MiBrend 2026" />
```

Результат в браузере:

- форма To-Do;
- форма RabbitMQ;
- форма Small image;
- форма Large image;
- поле для watermark.

### `app/static/app.js`

Роль: оживляет dashboard. Именно этот файл реагирует на клики.

Create To-Do:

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

Картинки:

```javascript
await requestJson("/images/process/", {
  method: "POST",
  headers: jsonHeaders,
  body: JSON.stringify(payload),
});
```

Результат: когда ты нажимаешь кнопку в браузере, JavaScript отправляет запрос в FastAPI.

### `app/image_routes.py`

Роль: принимает запросы на обработку картинок и решает, в какую очередь отправить задачу.

Главная логика:

```python
def classify_image_queue(image_size_kb: int) -> tuple[str, str]:
    if image_size_kb <= SMALL_IMAGE_MAX_KB:
        return "small", SMALL_IMAGE_QUEUE
    return "large", LARGE_IMAGE_QUEUE
```

Что это значит:

- если `Size KB` меньше или равно `1024`, задача идёт в `small_images`;
- если больше `1024`, задача идёт в `large_images`.

Для large image FastAPI передаёт watermark в Celery:

```python
if image_type == "large":
    args.append(payload.watermark_text)
```

### `parallel_image_processor/tasks.py`

Роль: Celery-задачи.

Small image:

```python
def process_small_image(self, image_path: str) -> dict[str, str]:
    output_path = resize_image(image_path, size=(200, 200))
```

Результат: картинка уменьшается.

Large image:

```python
def process_large_image(self, image_path: str, watermark_text: str | None = None) -> dict[str, str]:
    watermark = watermark_text or IMAGE_WATERMARK_TEXT
    output_path = add_watermark(image_path, watermark=watermark)
```

Результат: на картинку добавляется watermark.

### `parallel_image_processor/utils.py`

Роль: реальная работа с картинками через Pillow.

Где рисуется watermark:

```python
position = (
    max(margin, image.width - text_width - margin),
    max(margin, image.height - text_height - margin),
)
```

Это правый нижний угол.

Сама надпись рисуется здесь:

```python
draw.text(position, watermark, fill=(255, 255, 255, 230), font=font)
```

Результат появляется в:

```text
media/processed/
```

## 3. Установка Playwright для Python

Playwright нужен, чтобы автоматически открыть браузер и проверить dashboard.

### Шаг 1. Открой PowerShell в папке проекта

Папка проекта:

```powershell
cd D:\VSCode_Python_Projects_26\FastAPI_Mongo_db_Pet_project_2_26
```

### Шаг 2. Активируй виртуальное окружение

```powershell
.\venv\Scripts\activate
```

Если всё хорошо, слева в терминале появится `(venv)`.

### Шаг 3. Проверь Python

```powershell
python --version
```

Ожидаемо:

```text
Python 3.12.10
```

### Шаг 4. Установи Playwright

```powershell
pip install playwright
```

### Шаг 5. Установи браузер Chromium для Playwright

```powershell
python -m playwright install chromium
```

Это скачает браузер, которым Playwright будет управлять автоматически.

Проверка установки:

```powershell
python -c "from playwright.sync_api import sync_playwright; print('Playwright works')"
```

Ожидаемо:

```text
Playwright works
```

## 4. Запуск проекта

Запусти всё через Docker:

```powershell
.\up.ps1
```

Проверь контейнеры:

```powershell
docker compose ps
```

Ожидаемо:

- `fastapi-app` должен быть `Up`;
- `celery-image-worker` должен быть `Up`;
- `flower-monitor` должен быть `Up`;
- `redis-cache` должен быть `healthy`;
- `rabbitmq-broker` должен быть `healthy`;
- `rabbitmq-task-consumer` должен быть `Up`.

Открой dashboard:

```text
http://127.0.0.1:8000/dashboard
```

## 5. Ручная проверка dashboard

### Проверка 1. Create To-Do

Что сделать:

1. В `Title` напиши `My first dashboard task`.
2. В `Description` напиши `Checking FastAPI and MongoDB`.
3. Нажми `Create To-Do`.

Что происходит под капотом:

- браузер запускает JavaScript из `app/static/app.js`;
- JavaScript отправляет `POST /todos/`;
- FastAPI обрабатывает запрос в `app/routes.py`;
- задача сохраняется в MongoDB.

Где увидеть результат:

- в dashboard список To-Do обновится;
- в Swagger можно проверить `GET /todos/`;
- в MongoDB Atlas можно увидеть документ.

### Проверка 2. RabbitMQ Text Task

Что сделать:

1. В поле `Task text` напиши `Hello from dashboard`.
2. Нажми `Send To RabbitMQ`.

Что происходит:

- frontend отправляет `POST /rabbitmq/send-task/`;
- FastAPI вызывает producer;
- producer публикует сообщение в RabbitMQ;
- `rabbitmq-consumer` забирает сообщение;
- результат сохраняется в MongoDB collection `task_results`.

Код для изучения:

- `app/rabbitmq_routes.py`;
- `producer/producer.py`;
- `consumer/worker.py`;
- `consumer/processor.py`.

### Проверка 3. Send Small Image

Что сделать:

1. В `Sample image` выбери `small_landscape.jpg`.
2. Нажми `Use For Small`.
3. Проверь, что `Size KB` меньше `1024`.
4. Нажми `Send Small Image`.
5. Нажимай `Check Status`, пока не будет `SUCCESS`.

Что происходит:

- FastAPI видит маленький размер;
- задача идёт в `small_images`;
- Celery вызывает `resize_image`;
- результат сохраняется как `media/processed/small_landscape_small.jpg`.

Где увидеть результат:

- в dashboard в блоке `Processed result`;
- в папке `media/processed`;
- в JSON поле `output_url`.

### Проверка 4. Send Large Image и watermark

Что сделать:

1. В `Sample image` выбери `large_banner.jpg`.
2. Нажми `Use For Large`.
3. Убедись, что `Size KB` больше `1024`, например `2048`.
4. В `Watermark text` напиши `MiBrend 2026`.
5. Нажми `Send Large Image`.
6. Нажимай `Check Status`, пока не будет `SUCCESS`.

Что происходит:

- FastAPI видит размер больше `1024`;
- задача идёт в `large_images`;
- Celery вызывает `process_large_image`;
- `process_large_image` передаёт текст watermark в `add_watermark`;
- Pillow рисует текст в правом нижнем углу.

Где увидеть результат:

- dashboard покажет обработанную картинку;
- файл будет здесь: `media/processed/large_banner_watermarked.jpg`;
- JSON покажет `"watermark": "MiBrend 2026"`.

## 6. Автоматическая проверка Playwright

После установки Playwright и запуска Docker выполни:

```powershell
python tests/browser_dashboard_check.py
```

Что делает скрипт:

1. Открывает Chromium.
2. Заходит на `http://127.0.0.1:8000/dashboard`.
3. Проверяет, что видны кнопки:
   - `Create To-Do`;
   - `Send To RabbitMQ`;
   - `Send Small Image`;
   - `Send Large Image`.
4. Создаёт To-Do.
5. Отправляет RabbitMQ-задачу.
6. Отправляет small image.
7. Ждёт `SUCCESS`.
8. Отправляет large image с watermark `Playwright MiBrend 2026`.
9. Ждёт `SUCCESS`.
10. Делает screenshot.

Ожидаемый результат:

```text
Dashboard browser check passed.
Screenshot: media/processed/playwright_dashboard_check.png
```

## 7. Проверка через Swagger

Открой:

```text
http://127.0.0.1:8000/docs
```

Проверь endpoints:

- `GET /` — базовая проверка API;
- `POST /todos/` — создать To-Do;
- `GET /todos/` — список To-Do;
- `POST /rabbitmq/send-task/` — отправить RabbitMQ-задачу;
- `GET /images/samples/` — список sample-картинок;
- `POST /images/process/` — отправить картинку в Celery;
- `GET /images/tasks/{task_id}` — проверить Celery-задачу.

## 8. Как остановить проект

Когда закончила проверку:

```powershell
.\down.ps1
```

Или:

```powershell
docker compose down
```

## 9. Мини-карта: кнопка -> код -> результат

| Кнопка | Frontend | Backend | Очередь/сервис | Результат |
| --- | --- | --- | --- | --- |
| `Create To-Do` | `app/static/app.js` | `app/routes.py` | MongoDB | новая задача в списке |
| `Send To RabbitMQ` | `app/static/app.js` | `app/rabbitmq_routes.py` | RabbitMQ | текстовая задача обработана consumer |
| `Send Small Image` | `app/static/app.js` | `app/image_routes.py` | `small_images` | уменьшенная картинка |
| `Send Large Image` | `app/static/app.js` | `app/image_routes.py` | `large_images` | картинка с watermark |
| `Check Status` | `app/static/app.js` | `app/image_routes.py` | Celery result backend | JSON-статус и preview |

