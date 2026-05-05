# FastAPI + MongoDB + Redis + RabbitMQ To-Do API

## Українська версія

Навчальний backend-проєкт, у якому реалізовано REST API для списку завдань на `FastAPI`, збереження даних у `MongoDB Atlas`, кешування частих запитів у `Redis` та асинхронну відправку задач через `RabbitMQ`.

### Ідея проєкту

У цьому проєкті я послідовно опрацювала кілька ключових інструментів backend-розробки:

- `FastAPI` для побудови швидкого та зручного API;
- `MongoDB Atlas` як хмарну NoSQL базу даних;
- `Redis` як окремий шар кешування для пришвидшення повторних звернень;
- `RabbitMQ` як брокер повідомлень для асинхронної обробки задач.

У результаті було створено API для роботи із завданнями, де:

- дані зберігаються в `MongoDB`;
- повторні запити до одного завдання можуть обслуговуватись через `Redis`;
- кеш очищується після оновлення або видалення запису;
- Redis запускається окремо через Docker;
- задачі можна поставити в чергу через FastAPI, а окремий воркер забирає їх з RabbitMQ та зберігає результат у MongoDB.

### Що реалізовано

У проєкті підтримуються такі endpoints:

- `GET /` — кореневий маршрут для перевірки, що API працює;
- `POST /todos/` — створення нового завдання;
- `GET /todos/` — отримання списку всіх завдань;
- `GET /todos/{task_id}` — отримання одного завдання за `id`;
- `PUT /todos/{task_id}` — оновлення завдання;
- `DELETE /todos/{task_id}` — видалення завдання;
- `POST /rabbitmq/send-task/` — відправка текстової задачі в чергу RabbitMQ.
- `POST /images/process/` — відправка одного зображення в Celery-чергу `small_images` або `large_images`;
- `POST /images/process/bulk/` — масова публікація задач для демонстрації високого навантаження;
- `GET /images/tasks/{task_id}` — перевірка стану Celery-задачі.

### Робота з MongoDB

MongoDB Atlas використовується як основне постійне сховище.  
Кожне завдання містить:

- `title`
- `description`
- `is_completed`

Підключення до бази налаштовується через `.env`, а доступ до колекції організовано через `Motor`.

### Робота з Redis

Redis був доданий для вивчення кешування за патерном `cache-aside`.

Логіка така:

1. Перший запит до `GET /todos/{task_id}` перевіряє Redis.
2. Якщо ключ відсутній, з'являється `Cache miss`, і дані читаються з MongoDB.
3. Після цього завдання записується в Redis на визначений час життя ключа.
4. Повторний запит до того самого `task_id` дає `Cache hit`, і дані повертаються вже з кешу.
5. Після `PUT` або `DELETE` кеш для конкретного завдання скидається.

Таким чином у проєкті на практиці показано різницю між основним сховищем даних і швидким тимчасовим кешем.

### Робота з RabbitMQ

RabbitMQ у цьому проєкті показує приклад асинхронної взаємодії між продюсером і консьюмером.

Схема роботи така:

1. Клієнт надсилає `POST /rabbitmq/send-task/`.
2. FastAPI публікує повідомлення в чергу `task_queue`.
3. `consumer/worker.py` забирає повідомлення з RabbitMQ.
4. `consumer/processor.py` імітує довгу обробку.
5. Після обробки результат зберігається в MongoDB у колекцію `task_results`.

Таким чином в одному проєкті можна наочно побачити і CRUD API, і кешування, і брокер повідомлень.

### Основні технології

- Python 3.12.10
- FastAPI
- Uvicorn
- MongoDB Atlas
- Motor
- Redis
- RabbitMQ
- Pika
- Celery
- Pillow
- Flower
- Docker Compose
- Pytest

### Структура проєкту

```text
app/
  cache.py
  database.py
  main.py
  models.py
  rabbitmq_routes.py
  routes.py
producer/
  app.py
  producer.py
consumer/
  processor.py
  worker.py
parallel_image_processor/
  celery_app.py
  settings.py
  tasks.py
  utils.py
tests/
  test_main.py
docs/images/
.env.example
docker-compose.yml
requirements.txt
README.md
```

### Встановлення та запуск

#### 1. Клонування репозиторію

```powershell
git clone <URL_ВАШОГО_РЕПОЗИТОРІЮ>
cd FastAPI_Mongo_db_Pet_project_2_26
```

#### 2. Створення віртуального середовища

```powershell
python -m venv venv
venv\Scripts\activate
```

#### 3. Встановлення залежностей

```powershell
pip install -r requirements.txt
```

#### 4. Налаштування `.env`

Створіть `.env` на основі `.env.example`:

```env
MONGO_URL=your_mongodb_connection_string
DATABASE_NAME=todo_db
REDIS_URL=redis://localhost:6379/0
CACHE_TTL_SECONDS=600
RABBITMQ_URL=amqp://guest:guest@localhost:5672/
RABBITMQ_QUEUE=task_queue
RABBITMQ_RESULTS_COLLECTION=task_results
CELERY_BROKER_URL=pyamqp://guest:guest@localhost//
CELERY_RESULT_BACKEND=rpc://
SMALL_IMAGE_QUEUE=small_images
LARGE_IMAGE_QUEUE=large_images
SMALL_IMAGE_MAX_KB=1024
IMAGE_PROCESSOR_MEDIA_ROOT=media
IMAGE_WATERMARK_TEXT=MiBrend 2026
```

#### 5. Запуск усього проєкту через Docker Compose

Тепер Docker Compose запускає одразу весь робочий набір сервісів:

- `api` — FastAPI на `http://127.0.0.1:8000`;
- `celery` — Celery-воркер для черг `small_images` і `large_images`;
- `flower` — моніторинг Celery на `http://127.0.0.1:5555`;
- `redis` — Redis cache на порту `6379`;
- `rabbitmq` — RabbitMQ broker і Management UI на `http://127.0.0.1:15672`;
- `rabbitmq-consumer` — окремий consumer для прикладу з `POST /rabbitmq/send-task/`.

Найкоротший запуск у Windows PowerShell:

```powershell
.\up.ps1
```

Те саме напряму через Docker:

```powershell
docker compose up --build -d
```

Перевірити, що контейнери запущені:

```powershell
docker compose ps
```

Зупинити весь проєкт:

```powershell
.\down.ps1
```

Або напряму:

```powershell
docker compose down
```

Основні адреси після запуску:

```text
FastAPI Swagger: http://127.0.0.1:8000/docs
Dashboard:       http://127.0.0.1:8000/dashboard
Flower:          http://127.0.0.1:5555
RabbitMQ UI:     http://127.0.0.1:15672
RabbitMQ login:  guest / guest
```

Через `Dashboard` можна перевірити основні кнопки без ручного JSON:

- `Create To-Do` створює запис у MongoDB через `POST /todos/`;
- `Send To RabbitMQ` відправляє текстову задачу через `POST /rabbitmq/send-task/`;
- `Send Small Image` відправляє картинку в Celery-чергу `small_images`;
- `Send Large Image` відправляє картинку в Celery-чергу `large_images` і додає watermark;
- `Check Status` перевіряє Celery task id і показує результат, якщо задача завершилась.

У блоці `Sample image` можна вибрати файл із `media/samples`, натиснути `Use For Small` або `Use For Large`, і dashboard сам підставить шлях до картинки. Для `Large image` можна окремо змінити поле `Watermark text`, наприклад `MiBrend 2026`.

Подивитися логи всіх сервісів:

```powershell
docker compose logs -f
```

Логи тільки FastAPI або Celery:

```powershell
docker compose logs -f api
docker compose logs -f celery
```

#### 6. Перевірка Redis і RabbitMQ

```powershell
docker exec -it redis-cache redis-cli
```

Перевірка Redis:

```text
PING
```

RabbitMQ Management UI буде доступний за адресою:

```text
http://localhost:15672
```

Стандартний логін і пароль:

```text
guest / guest
```

#### 7. Локальний запуск без Docker, якщо потрібен

```powershell
uvicorn app.main:app --reload
```

Swagger UI буде доступний за адресою:

```text
http://127.0.0.1:8000/docs
```

Для повної відповідності навчальному прикладу можна також запускати API так:

```powershell
uvicorn producer.app:app --reload
```

#### 7. Запуск консьюмера

В окремому терміналі:

```powershell
python -m consumer.worker
```

Або так:

```powershell
python consumer/worker.py
```

### Як перевірити кешування

1. Створити нове завдання через `POST /todos/`.
2. Викликати `GET /todos/{task_id}` вперше.
   У терміналі з'явиться `Cache miss`.
3. Викликати той самий `GET /todos/{task_id}` вдруге.
   У терміналі з'явиться `Cache hit`.
4. Перевірити ключ у Redis:

```powershell
docker exec -it redis-cache redis-cli
```

```text
GET todo:<task_id>
TTL todo:<task_id>
```

5. Виконати `PUT /todos/{task_id}`.
6. Повторно викликати `GET /todos/{task_id}` і переконатися, що кеш створився заново.

### Як перевірити RabbitMQ покроково

1. Переконайтеся, що `docker compose up -d` запустив `redis-cache` і `rabbitmq-broker`.
2. Запустіть FastAPI:

```powershell
uvicorn app.main:app --reload
```

3. У другому терміналі запустіть воркер:

```powershell
python -m consumer.worker
```

Або:

```powershell
python consumer/worker.py
```

4. Відкрийте Swagger:

```text
http://127.0.0.1:8000/docs
```

5. Викличте `POST /rabbitmq/send-task/` з таким JSON:

```json
{
  "task": "Hello, RabbitMQ!"
}
```

6. Перевірте відповідь API. Ви маєте отримати:

```json
{
  "status": "Task sent",
  "task": "Hello, RabbitMQ!",
  "queue": "task_queue"
}
```

7. Подивіться на консоль воркера. Там має з'явитися приблизно таке:

```text
[x] Received task: Hello, RabbitMQ!
[x] Processing task: Hello, RabbitMQ!
[x] Task completed and saved to MongoDB: <id>
```

8. Для перевірки паралельної обробки відкрийте ще один або два термінали й запустіть ще кілька воркерів:

```powershell
python consumer/worker.py
```

9. Надішліть кілька різних задач через Swagger або `curl`:

```powershell
curl -X POST "http://127.0.0.1:8000/rabbitmq/send-task/" -H "Content-Type: application/json" -d "{\"task\":\"Task 1\"}"
```
10. Переконайтеся, що задачі розподіляються між воркерами.

```powershell
python consumer/worker.py
``` -- відкрий декілька однакових терміналів з цим.

Правильні варіанти для Windows PowerShell:

curl.exe -X POST "http://127.0.0.1:8000/rabbitmq/send-task/" -H "Content-Type: application/json" -d "{\"task\":\"Task 1\"}"

Або ще краще, по-пауершеллівськи:

Invoke-RestMethod -Method POST `
  -Uri "http://127.0.0.1:8000/rabbitmq/send-task/" `
  -ContentType "application/json" `
  -Body '{"task":"Task 1"}'

Найпростіший і найнадійніший для тебе варіант:

irm -Method POST `
  -Uri "http://127.0.0.1:8000/rabbitmq/send-task/" `
  -ContentType "application/json" `
  -Body '{"task":"Task 1"}'

По воркерах: так, це нормально, що другий мовчить.

Чому так:

RabbitMQ не дублює одне повідомлення в обидва воркери одна задача йде тільки одному воркеру
якщо задач мало і ти відправляєш їх по одній, цілком може статися, що обидва рази їх забере один і той самий воркер другий воркер просто стоїть і чекає свою задачу

Як перевірити саме розподіл і «асинхронність»:

Залиш обидва воркери запущеними.
Швидко відправ одразу кілька задач підряд, наприклад 6 штук.

Для PowerShell:

1..6 | ForEach-Object {
  irm -Method POST `
    -Uri "http://127.0.0.1:8000/rabbitmq/send-task/" `
    -ContentType "application/json" `
    -Body "{""task"":""Task $_""}"
}

Після цього дивись в обидва вікна воркерів. Зазвичай буде приблизно так:

один воркер взяв Task 1, потім Task 3, Task 5
другий воркер взяв Task 2, потім Task 4, Task 6

Не завжди ідеально по порядку, але розподіл ти побачиш.

11. За бажанням відкрийте RabbitMQ UI на `http://localhost:15672` і перевірте чергу `task_queue`.

12. Для перевірки результатів відкрийте MongoDB Atlas і подивіться колекцію `task_results`.

### Модуль Celery: паралельна обробка зображень

Цей блок дописує навчальний приклад з лекції про паралельну систему з високим навантаженням. Старий приклад з `pika` лишається для базового RabbitMQ, а новий модуль показує саме Celery: задачі, маршрутизацію по чергах, воркери, Flower і API для публікації задач.

Що додано:

- [parallel_image_processor/settings.py](D:/VSCode_Python_Projects_26/FastAPI_Mongo_db_Pet_project_2_26/parallel_image_processor/settings.py) — конфігурація RabbitMQ/Celery, назви черг і поріг між малими та великими зображеннями.
- [parallel_image_processor/celery_app.py](D:/VSCode_Python_Projects_26/FastAPI_Mongo_db_Pet_project_2_26/parallel_image_processor/celery_app.py) — створення Celery-додатка та `task_routes`, які відправляють різні задачі у різні черги.
- [parallel_image_processor/tasks.py](D:/VSCode_Python_Projects_26/FastAPI_Mongo_db_Pet_project_2_26/parallel_image_processor/tasks.py) — задачі `process_small_image` і `process_large_image`.
- [parallel_image_processor/utils.py](D:/VSCode_Python_Projects_26/FastAPI_Mongo_db_Pet_project_2_26/parallel_image_processor/utils.py) — реальна обробка зображень через Pillow: зменшення розміру та водяний знак.
- [app/image_routes.py](D:/VSCode_Python_Projects_26/FastAPI_Mongo_db_Pet_project_2_26/app/image_routes.py) — FastAPI endpoints для публікації одиночних і масових задач.

Логіка розподілу така:

- якщо `image_size_kb <= SMALL_IMAGE_MAX_KB`, задача йде в чергу `small_images`;
- якщо зображення більше, задача йде в чергу `large_images`;
- окремі воркери слухають окремі черги, тому великі задачі не блокують маленькі.

Якщо весь проєкт уже запущений через Docker Compose, окремо запускати RabbitMQ, FastAPI, Celery і Flower більше не потрібно:

```powershell
.\up.ps1
```

Або:

```powershell
docker compose up --build -d
```

Celery-воркер у Docker слухає одразу дві черги:

```text
small_images,large_images
```

Flower буде доступний тут:

```text
http://localhost:5555
```

Логи Celery:

```powershell
docker compose logs -f celery
```

Текст watermark за замовчуванням налаштовується через змінну:

```text
IMAGE_WATERMARK_TEXT=MiBrend 2026
```

Але в dashboard його можна змінити прямо перед запуском великої картинки в полі `Watermark text`. Це значення піде тільки в конкретну Celery-задачу.

Що означає `Large image` у цьому проєкті:

- frontend відправляє `image_path`, `image_size_kb` і, для великої картинки, `watermark_text`;
- FastAPI дивиться на `image_size_kb`;
- якщо `image_size_kb <= SMALL_IMAGE_MAX_KB`, задача йде в `small_images`;
- якщо `image_size_kb > SMALL_IMAGE_MAX_KB`, задача йде в `large_images`;
- `large_images` запускає `process_large_image`, а там викликається `add_watermark`.

Тобто зараз "велика картинка" визначається числом, яке ти отправляешь у полі `Size KB`, а не автоматично вимірюється з файлу. Сам watermark змінюється або через `.env` (`IMAGE_WATERMARK_TEXT`), або прямо в dashboard у полі `Watermark text`.

Приклад відправки одного зображення:

```powershell
irm -Method POST `
  -Uri "http://127.0.0.1:8000/images/process/" `
  -ContentType "application/json" `
  -Body '{"image_path":"/app/media/samples/small_landscape.jpg","image_size_kb":512}'
```

Приклад перевірки великого зображення з watermark `MiBrend 2026`:

```powershell
irm -Method POST `
  -Uri "http://127.0.0.1:8000/images/process/" `
  -ContentType "application/json" `
  -Body '{"image_path":"/app/media/samples/large_banner.jpg","image_size_kb":2048}'
```

Приклад високого навантаження через API:

```powershell
irm -Method POST `
  -Uri "http://127.0.0.1:8000/images/process/bulk/" `
  -ContentType "application/json" `
  -Body '{"small_count":100,"large_count":100}'
```

Перевірка стану задачі:

```powershell
irm "http://127.0.0.1:8000/images/tasks/<task_id>"
```

Після завершення великої задачі результат з'явиться у локальній папці:

```text
media/processed/large_banner_watermarked.jpg
```

Навіщо це потрібно:

- асинхронність: FastAPI швидко приймає запит і не чекає завершення обробки зображення;
- кілька черг: малі та великі зображення не заважають одне одному;
- масштабування: можна запустити більше воркерів для тієї черги, яка перевантажена;
- моніторинг: Flower показує активні задачі, стани, час виконання і воркерів;
- керованість: `worker_prefetch_multiplier=1` допомагає рівномірніше розподіляти довгі задачі між воркерами.

### Що було зроблено в межах навчання

У межах цього проєкту я:

- створила REST API на `FastAPI`;
- підключила `MongoDB Atlas` як основну базу даних;
- налаштувала `.env` для конфігурації підключень;
- інтегрувала `Redis` для кешування одного завдання за `id`;
- інтегрувала `RabbitMQ` для асинхронної відправки задач;
- додала `Celery` поверх RabbitMQ для паралельної обробки зображень у кількох чергах;
- додала `Pillow` для реального resize/watermark прикладу;
- додала `Flower` для моніторингу Celery-воркерів;
- додала окремого консьюмера, який обробляє повідомлення та записує результат у MongoDB;
- реалізувала інвалідацію кешу після зміни даних;
- навчилася запускати Redis і RabbitMQ через Docker;
- перевірила повний цикл CRUD-операцій через Swagger та MongoDB Atlas.

### Ілюстрації роботи проєкту

#### MongoDB Atlas: збережені документи в колекції `todos`

На цьому скриншоті видно, що завдання успішно зберігаються в хмарній базі даних `MongoDB Atlas`.

![MongoDB Atlas Data Explorer](docs/images/atlas-data-explorer.png)

#### Swagger: отримання списку всіх завдань

Скриншот демонструє успішний `GET /todos/` і повернення списку записів у форматі JSON.

![Swagger GET all todos](docs/images/swagger-get-all.png)

#### Swagger: створення нового завдання

Тут показано роботу `POST /todos/`, де нове завдання надсилається в API та зберігається в базі.

![Swagger POST todo](docs/images/swagger-post.png)

#### Swagger: видалення завдання

Скриншот показує успішну відповідь після `DELETE /todos/{task_id}`.

![Swagger DELETE todo](docs/images/swagger-delete.png)

#### Swagger: перевірка кореневого маршруту

Це базова перевірка, що API запущене й доступне.

![Swagger root route](docs/images/swagger-root.png)

### Короткий текст для навчальної здачі

> У цьому проєкті я реалізувала To-Do API на FastAPI.  
> Для збереження даних була підключена MongoDB Atlas, а для кешування повторних запитів — Redis.  
> Також я додала RabbitMQ для асинхронної постановки задач у чергу та окремого воркера для їх обробки.  
> Я реалізувала CRUD-операції, роботу з моделями, підключення через змінні середовища, кешування одного завдання за `id`, очищення кешу після оновлення або видалення запису та збереження результатів асинхронної обробки в MongoDB.  
> Redis і RabbitMQ було винесено в окремі Docker-сервіси, що зробило локальний запуск зручним і відтворюваним.

### Команди для публікації на GitHub

Якщо репозиторій ще не ініціалізовано:

```powershell
git init
git add .
git commit -m "Initial FastAPI MongoDB Redis project"
git branch -M main
git remote add origin <URL_ВАШОГО_GITHUB_РЕПОЗИТОРІЮ>
git push -u origin main
```

Якщо репозиторій уже існує:

```powershell
git add .
git commit -m "Update README with Ukrainian docs and screenshots"
git push
```

### Корисні примітки

- `.env` не потрібно додавати в GitHub;
- `MongoDB Atlas` використовується як віддалена база даних;
- `Redis` запускається локально через Docker Compose;
- час життя кешу налаштовується через `CACHE_TTL_SECONDS`.

---

## English Summary

This project is a study-oriented To-Do API built with `FastAPI`, using `MongoDB Atlas` as the main database and `Redis` for caching repeated requests.

### What was implemented

- CRUD operations for tasks
- MongoDB Atlas integration
- Redis cache for `GET /todos/{task_id}`
- Cache invalidation after update and delete
- Docker Compose setup for Redis
- Environment-based configuration with `.env`

### Short description

This project demonstrates how a backend application can combine `FastAPI`, `MongoDB`, and `Redis` in one workflow.  
Tasks are stored in MongoDB, while repeated reads of a single task can be served from Redis for better performance.  
The project also shows practical work with REST API routes, cloud database integration, Docker-based local services, and basic caching strategy implementation.
