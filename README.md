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

- Python 3.14
- FastAPI
- Uvicorn
- MongoDB Atlas
- Motor
- Redis
- RabbitMQ
- Pika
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
```

#### 5. Запуск Redis і RabbitMQ

```powershell
docker compose up -d
```

Перевірка Redis:

```powershell
docker exec -it redis-cache redis-cli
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

#### 6. Запуск FastAPI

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

### Що було зроблено в межах навчання

У межах цього проєкту я:

- створила REST API на `FastAPI`;
- підключила `MongoDB Atlas` як основну базу даних;
- налаштувала `.env` для конфігурації підключень;
- інтегрувала `Redis` для кешування одного завдання за `id`;
- інтегрувала `RabbitMQ` для асинхронної відправки задач;
- додала окремого консьюмера, який обробляє повідомлення та записує результат у MongoDB;
- реалізувала інвалідацію кешу після зміни даних;
- навчилася запускати Redis і RabbitMQ через Docker;
- перевірила повний цикл CRUD-операцій через Swagger та MongoDB Atlas.

### Ілюстрації роботи проєкту

#### MongoDB Atlas: збережені документи в колекції `todos`

На цьому скриншоті видно, що завдання успішно зберігаються в хмарній базі даних `MongoDB Atlas`.

![MongoDB Atlas Data Explorer](https://raw.githubusercontent.com/Marina4e/fast-api-mongodb-redis_pet-project-2/main/docs/images/atlas-data-explorer.png)

#### Swagger: отримання списку всіх завдань

Скриншот демонструє успішний `GET /todos/` і повернення списку записів у форматі JSON.

![Swagger GET all todos](https://raw.githubusercontent.com/Marina4e/fast-api-mongodb-redis_pet-project-2/main/docs/images/swagger-get-all.png)

#### Swagger: створення нового завдання

Тут показано роботу `POST /todos/`, де нове завдання надсилається в API та зберігається в базі.

![Swagger POST todo](https://raw.githubusercontent.com/Marina4e/fast-api-mongodb-redis_pet-project-2/main/docs/images/swagger-post.png)

#### Swagger: видалення завдання

Скриншот показує успішну відповідь після `DELETE /todos/{task_id}`.

![Swagger DELETE todo](https://raw.githubusercontent.com/Marina4e/fast-api-mongodb-redis_pet-project-2/main/docs/images/swagger-delete.png)

#### Swagger: перевірка кореневого маршруту

Це базова перевірка, що API запущене й доступне.

![Swagger root route](https://raw.githubusercontent.com/Marina4e/fast-api-mongodb-redis_pet-project-2/main/docs/images/swagger-root.png)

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
