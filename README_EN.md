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

Ukrainian version: [README.md](README.md)

This is a training backend project that combines:

- CRUD API for tasks;
- `Redis` caching;
- `RabbitMQ` message queue;
- image processing through `Celery`;
- a local browser dashboard;
- Swagger for API checks;
- `Flower`, `RabbitMQ UI`, and `Mongo Browser` for visual service checks.

## Fastest start for a user

For the local demo, you do not need to manually edit `.env` if you run the full Docker stack.

1. Start `Docker Desktop`
2. Run:

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

After that, the main demo window will open:

```text
http://127.0.0.1:8000/dashboard
```

To open all main pages in the browser:

```powershell
.\open_browser.ps1
```

To stop the project:

```powershell
.\down.ps1
```

## What the user will see

### 1. Dashboard

Address:

```text
http://127.0.0.1:8000/dashboard
```

How to open it:

- `.\start_demo.ps1`
- or `.\up.ps1`, then open the address manually

What you can do there:

- create a new task;
- search tasks;
- filter tasks by status;
- edit tasks;
- mark a task as completed;
- return a completed task back to work;
- delete tasks;
- send a text task to `RabbitMQ`;
- upload a new image;
- use demo images from the library;
- send a small image task;
- send a large image task with a watermark;
- check Celery task status;
- view image processing history.

The top dashboard buttons open:

- `Swagger`
- `Health`
- `Metrics`
- `Flower`
- `RabbitMQ UI`
- `Mongo Browser`

### 2. Swagger UI

Address:

```text
http://127.0.0.1:8000/docs
```

How to open it:

- `.\open_browser.ps1`
- or manually after `.\up.ps1`

What to check there first:

- `GET /`
- `POST /todos/`
- `GET /todos/`
- `DELETE /todos/{task_id}`
- `POST /rabbitmq/send-task/`
- `POST /images/process/`

### 3. API root route

Address:

```text
http://127.0.0.1:8000/
```

What you will see there:

- JSON with links to the dashboard, docs, health, metrics, flower, rabbitmq, and database browser

### 4. Health

Address:

```text
http://127.0.0.1:8000/health
```

What you will see there:

- `mongodb` status
- `redis` status
- `rabbitmq` status

### 5. Flower

Address:

```text
http://127.0.0.1:5555
```

What you will see there:

- Celery worker
- active tasks
- completed tasks

### 6. RabbitMQ UI

Address:

```text
http://127.0.0.1:15672
```

Login and password:

```text
guest / guest
```

What you will see there:

- RabbitMQ queues
- broker status

### 7. Mongo Browser

Address:

```text
http://127.0.0.1:8081/db/todo_db/todos
```

What you will see there:

- the local `todos` collection
- documents created through the dashboard or Swagger

### 8. MongoDB Atlas Data Explorer

This is not a local page, but a cloud check.

How to reach it:

1. Log in to `MongoDB Atlas`
2. Open your cluster
3. Click `Browse Collections`
4. Open the `todo_db` database
5. Open the `todos` collection

The screenshot below shows that exact scenario.

## Fastest teacher demo scenario

1. Run:

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

2. On the dashboard:

- create a new task;
- click `Оновити список`;
- mark the task as completed or delete it;
- in the RabbitMQ block click `Надіслати в RabbitMQ`;
- in the Celery block click `У small queue` or `У large queue`;
- click `Перевірити статус`.

3. If needed, open Swagger:

```text
http://127.0.0.1:8000/docs
```

4. For an automated technical check, run:

```powershell
.\smoke_test.ps1
```

## Main commands

### For a user

Setup:

```powershell
.\setup_local.ps1
```

Start the full demo:

```powershell
.\start_demo.ps1
```

Start the stack without opening the browser:

```powershell
.\up.ps1
```

Open all browser pages:

```powershell
.\open_browser.ps1
```

Automated check:

```powershell
.\smoke_test.ps1
```

Stop everything:

```powershell
.\down.ps1
```

### For a developer

Linter and tests:

```powershell
.\dev_check.ps1
```

Rebuild `venv` after renaming the project folder:

```powershell
.\reset_venv.ps1
```

Run the local API without `uvicorn.exe`:

```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## Why there were launch errors

There were two main problems before:

- old hardcoded container names in `docker-compose.yml`;
- broken `uvicorn.exe` after renaming or moving the project folder.

What has already been fixed in this project:

- `container_name` was removed from `docker-compose.yml`;
- API launch was switched to `python -m uvicorn`;
- `reset_venv.ps1` was added;
- `open_browser.ps1` and `dev_check.ps1` were added;
- README and command docs were rewritten for real Windows usage.

## If you see errors again

### 1. Docker does not start

Check that:

- `Docker Desktop` is running;
- ports `8000`, `5555`, `15672`, and `8081` are free;
- the previous stack was stopped with `.\down.ps1`.

### 2. `uvicorn` does not work after the folder was renamed

Run:

```powershell
.\reset_venv.ps1
```

### 3. You just want a quick health check

Run:

```powershell
.\smoke_test.ps1
```

## Screenshots

### Dashboard

Local browser dashboard for the project.

![Dashboard preview](docs/images/dashboard-preview.png)

### Swagger: root route

![Swagger root route](docs/images/swagger-root.png)

### Swagger: create task

![Swagger POST todo](docs/images/swagger-post.png)

### Swagger: task list

![Swagger GET all todos](docs/images/swagger-get-all.png)

### Swagger: delete task

![Swagger DELETE todo](docs/images/swagger-delete.png)

### MongoDB Atlas Data Explorer

![MongoDB Atlas Data Explorer](docs/images/atlas-data-explorer.png)

## Separate command files

- Ukrainian version: [docs/COMMANDS.md](docs/COMMANDS.md)
- Ukrainian copy: [docs/COMMANDS_UA.md](docs/COMMANDS_UA.md)
- English version: [docs/COMMANDS_EN.md](docs/COMMANDS_EN.md)
