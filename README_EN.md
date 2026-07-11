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

Main README: [README.md](README.md)  
Ukrainian version: [README_UA.md](README_UA.md)

This repository is easiest to review as a ready-to-run browser demo. If you are checking the project as a reviewer, use the short flow below.

## What this project demonstrates

- task CRUD with `FastAPI + MongoDB`
- caching through `Redis`
- a `RabbitMQ` message queue
- `Celery` for `small` and `large` image tasks
- a dashboard that exposes backend features without manual JSON work
- image processing history stored in `MongoDB`
- `CI` via `GitHub Actions`
- readiness for `Render` deployment

## Quick review start

1. Open `Docker Desktop`.
2. In `VS Code Terminal`, run:

```powershell
.\setup_local.ps1
.\start_demo.ps1
```

3. If the browser does not open automatically, open:

```text
http://127.0.0.1:8000/dashboard
```

4. If you want all project pages, run:

```powershell
.\open_browser.ps1
```

5. When you finish the review, stop the stack:

```powershell
.\down.ps1
```

`setup_local.ps1` automatically creates `.env` from `.env.example`, so no manual local configuration is required for the demo flow.

## Main commands

| Command | Purpose |
| --- | --- |
| `.\setup_local.ps1` | Creates `venv`, installs dependencies, copies `.env.example` to `.env` |
| `.\start_demo.ps1` | Starts the Docker stack and opens the dashboard |
| `.\up.ps1` | Starts the stack without opening the browser |
| `.\open_browser.ps1` | Opens dashboard, Swagger, Health, Flower, RabbitMQ UI, and Mongo Browser |
| `.\smoke_test.ps1` | Runs a quick end-to-end check for API, RabbitMQ, Celery, and metrics |
| `.\dev_check.ps1` | Runs `ruff` and `pytest` |
| `.\down.ps1` | Stops the Docker stack |

## Review scenario

1. Open the `Dashboard` and confirm that it acts as the main browser entry point for the project.
2. In the `MongoDB Tasks` block, create a task and verify search, filtering, editing, completion, return-to-work, and delete flows.
3. In the `RabbitMQ Text Task` block, click `Send to RabbitMQ` and confirm that the UI receives a valid broker/consumer response.
4. In the `Celery Image Processing` block, upload your own image and confirm that it appears in `uploadResult` and becomes active for both queues.
5. Click `Send small image`, then `Check status`, and confirm the processed preview plus a new entry in image history.
6. Click `Send large image` and confirm the separate watermark queue plus a new history entry.
7. Open `Swagger`, `Health`, `Metrics`, `Flower`, `RabbitMQ UI`, and `Mongo Browser` and confirm that the dashboard connects the frontend with the service inspection tools.

## Browser pages

| Page | URL | What to inspect |
| --- | --- | --- |
| Dashboard | `http://127.0.0.1:8000/dashboard` | Main review scenario |
| Root URL | `http://127.0.0.1:8000/` | Redirect to dashboard |
| Swagger | `http://127.0.0.1:8000/docs` | Manual API verification |
| Health | `http://127.0.0.1:8000/health` | `mongodb`, `redis`, `rabbitmq` |
| Metrics | `http://127.0.0.1:8000/metrics` | Prometheus metrics |
| Flower | `http://127.0.0.1:5555` | Celery tasks and worker |
| RabbitMQ UI | `http://127.0.0.1:15672` | Queues, broker, `guest / guest` |
| Mongo Browser | `http://127.0.0.1:8081/db/todo_db/todos` | Stored tasks and image history |

## What you can conclude after the review

- The project has a clear dashboard-oriented demo path.
- `MongoDB`, `Redis`, `RabbitMQ`, and `Celery` participate in the real user flow, not only in configuration.
- Image processing uses separate queues and returns a visible result in the browser UI.
- The repository is ready for technical checks through `CI`, `pytest`, `ruff`, and a browser smoke flow.

## Deploy note

For local review, `.env.example` is enough. On `Render`, the root URL opens the dashboard. If you need persistent image storage after redeploy, configure `OBJECT_STORAGE_MODE=cloudinary`, `CLOUDINARY_URL`, and `CLOUDINARY_FOLDER`.

If `Render` is not working for you, the closest free alternative for this stack is: [docs/guide/04_northflank_free.md](docs/guide/04_northflank_free.md)

## Render: minimum friction

1. Push the repository to `GitHub`.
2. Prepare the 5 external variables this stack requires:
`MONGO_URL`, `REDIS_URL`, `RABBITMQ_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`.
3. If you want uploaded and processed images to survive redeploys, also prepare:
`OBJECT_STORAGE_MODE=cloudinary`, `CLOUDINARY_URL`, `CLOUDINARY_FOLDER`.
4. Open `Render Dashboard` → `New` → `Blueprint`.
5. Connect the GitHub repository and select the `main` branch.
6. Confirm that `Blueprint Path` points to `render.yaml`.
7. Render will show the resources defined in the file: dashboard web service, Flower web service, Celery worker, and RabbitMQ consumer.
8. Fill the secret environment variables in the `fastapi-portfolio-shared` environment group.
9. If you want only the dashboard to be public, leave `FLOWER_UI_URL`, `RABBITMQ_UI_URL`, and `MONGO_EXPRESS_URL` empty.
10. Click `Deploy Blueprint` and wait for `Live` on the web service and `Started` on the workers.
11. Open the public URL of the dashboard service. The root URL automatically redirects to `/dashboard`.
12. After deploy, verify:
`/health`, one created task, `Send to RabbitMQ`, `Send small image`, `Check status`.

The easiest first deploy is to keep infrastructure buttons hidden and skip Cloudinary until the base flow works. After that, add `CLOUDINARY_URL` as a second step.

More detail: [docs/guide/03_render_dashboard.md](docs/guide/03_render_dashboard.md)

## Screenshots

<table>
  <tr>
    <td align="center"><img src="docs/images/dashboard-preview.png" width="250" alt="Dashboard preview" /><br><sub>Dashboard: project entry point</sub></td>
    <td align="center"><img src="docs/images/review-dashboard-top.png" width="250" alt="Dashboard top area" /><br><sub>Top links to service pages</sub></td>
    <td align="center"><img src="docs/images/review-task-cards.png" width="250" alt="Task cards in dashboard" /><br><sub>Task cards with create/edit/delete actions</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/review-image-panel.png" width="250" alt="Image panel before upload" /><br><sub>Image panel before upload</sub></td>
    <td align="center"><img src="docs/images/review-uploaded-image.png" width="250" alt="Uploaded image response" /><br><sub>Response after uploading a new image</sub></td>
    <td align="center"><img src="docs/images/review-image-preview.png" width="250" alt="Selected image preview" /><br><sub>Selected image before queue submission</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/review-image-pending.png" width="250" alt="Pending image task" /><br><sub>Small image task in pending state</sub></td>
    <td align="center"><img src="docs/images/review-image-history.png" width="250" alt="Image history cards" /><br><sub>Image history records from MongoDB</sub></td>
    <td align="center"><img src="docs/images/review-image-success.png" width="250" alt="Successful processed image" /><br><sub>Processed image shown in the UI</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/swagger-root.png" width="250" alt="Swagger root" /><br><sub>Swagger: base routes</sub></td>
    <td align="center"><img src="docs/images/swagger-post.png" width="250" alt="Swagger create task" /><br><sub>Swagger: create a task</sub></td>
    <td align="center"><img src="docs/images/swagger-get-all.png" width="250" alt="Swagger get all tasks" /><br><sub>Swagger: list tasks</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td align="center"><img src="docs/images/swagger-delete.png" width="250" alt="Swagger delete task" /><br><sub>Swagger: delete a task</sub></td>
    <td align="center"><img src="docs/images/atlas-data-explorer.png" width="250" alt="MongoDB Atlas Data Explorer" /><br><sub>MongoDB Atlas Data Explorer</sub></td>
  </tr>
</table>
