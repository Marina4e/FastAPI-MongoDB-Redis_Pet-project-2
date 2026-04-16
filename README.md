# FastAPI + MongoDB + Redis To-Do API

## Українська версія

Навчальний backend-проєкт, у якому реалізовано REST API для списку завдань на `FastAPI`, збереження даних у `MongoDB Atlas` та кешування частих запитів у `Redis`.

### Ідея проєкту

У цьому проєкті я послідовно опрацювала три ключові інструменти backend-розробки:

- `FastAPI` для побудови швидкого та зручного API;
- `MongoDB Atlas` як хмарну NoSQL базу даних;
- `Redis` як окремий шар кешування для пришвидшення повторних звернень.

У результаті було створено API для роботи із завданнями, де:

- дані зберігаються в `MongoDB`;
- повторні запити до одного завдання можуть обслуговуватись через `Redis`;
- кеш очищується після оновлення або видалення запису;
- Redis запускається окремо через Docker.

### Що реалізовано

У проєкті підтримуються такі endpoints:

- `GET /` — кореневий маршрут для перевірки, що API працює;
- `POST /todos/` — створення нового завдання;
- `GET /todos/` — отримання списку всіх завдань;
- `GET /todos/{task_id}` — отримання одного завдання за `id`;
- `PUT /todos/{task_id}` — оновлення завдання;
- `DELETE /todos/{task_id}` — видалення завдання.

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

### Основні технології

- Python 3.14
- FastAPI
- Uvicorn
- MongoDB Atlas
- Motor
- Redis
- Docker Compose
- Pytest

### Структура проєкту

```text
app/
  cache.py
  database.py
  main.py
  models.py
  routes.py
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
```

#### 5. Запуск Redis

```powershell
docker compose up -d
```

Перевірка Redis:

```powershell
docker exec -it redis-cache redis-cli
PING
```

#### 6. Запуск FastAPI

```powershell
uvicorn app.main:app --reload
```

Swagger UI буде доступний за адресою:

```text
http://127.0.0.1:8000/docs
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

### Що було зроблено в межах навчання

У межах цього проєкту я:

- створила REST API на `FastAPI`;
- підключила `MongoDB Atlas` як основну базу даних;
- налаштувала `.env` для конфігурації підключень;
- інтегрувала `Redis` для кешування одного завдання за `id`;
- реалізувала інвалідацію кешу після зміни даних;
- навчилася запускати Redis через Docker;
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
> Я реалізувала CRUD-операції, роботу з моделями, підключення через змінні середовища, кешування одного завдання за `id` та очищення кешу після оновлення або видалення запису.  
> Також Redis було винесено в окремий Docker-сервіс, що зробило локальний запуск зручним і відтворюваним.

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
