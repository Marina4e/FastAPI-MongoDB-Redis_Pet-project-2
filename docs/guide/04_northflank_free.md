# Northflank: free public demo

## Why Northflank is the closest free alternative

For this project, `Northflank` is currently the closest free alternative to Render because its free Developer Sandbox includes:

- `2 services`
- `2 jobs`
- `1 addon`

Source: [Northflank pricing](https://northflank.com/pricing) and [Northflank billing docs](https://northflank.com/docs/v1/application/billing/pricing-on-northflank).

This project now includes `start_combined_workers.py`, which lets you run:

- `Celery worker`
- `RabbitMQ consumer`

inside one background service.

That means you can use only:

- `1 public service` for FastAPI dashboard
- `1 private/background service` for workers

## Recommended free stack

Use these free external services:

- `MongoDB Atlas M0` for MongoDB
- `Upstash Redis Free` for Redis
- `CloudAMQP Little Lemur` for RabbitMQ
- `Northflank Sandbox` for the app itself

Official references:

- [MongoDB Atlas Free Cluster](https://www.mongodb.com/docs/atlas/tutorial/deploy-free-tier-cluster/)
- [Upstash Redis Free](https://upstash.com/pricing/redis)
- [CloudAMQP plans](https://www.cloudamqp.com/plans.html)
- [CloudAMQP free instance mention](https://www.cloudamqp.com/blog/part1-rabbitmq-for-beginners-what-is-rabbitmq.html)

## What will be public

Public:

- dashboard
- Swagger
- health
- metrics

Not public on the free plan:

- Flower

Reason:

- free Northflank Sandbox gives only `2 services`, so the third public service for Flower does not fit the free limit.

## What to create on Northflank

### Service 1: public dashboard

Create a service from the repository using the project `Dockerfile`.

Use the default command from the Dockerfile:

```text
uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

Make this service public.

### Service 2: combined background workers

Create a second service from the same repository and same `Dockerfile`.

Override the command with:

```text
python start_combined_workers.py
```

Do not make this service public.

## Environment variables

Set these in both services:

```text
MONGO_URL
DATABASE_NAME=todo_db
REDIS_URL
RABBITMQ_URL
RABBITMQ_QUEUE=task_queue
RABBITMQ_RESULTS_COLLECTION=task_results
CELERY_BROKER_URL
CELERY_RESULT_BACKEND=rpc://
CELERY_TIMEZONE=Europe/Kiev
SMALL_IMAGE_QUEUE=small_images
LARGE_IMAGE_QUEUE=large_images
SMALL_IMAGE_MAX_KB=1024
IMAGE_PROCESSOR_MEDIA_ROOT=media
IMAGE_WATERMARK_TEXT=MiBrend 2026
BROKER_CONNECTION_TIMEOUT=2
MAX_UPLOAD_SIZE_MB=10
IMAGE_JOBS_COLLECTION=image_jobs
OBJECT_STORAGE_MODE=local
CLOUDINARY_URL=
CLOUDINARY_FOLDER=fastapi-portfolio
FLOWER_UI_URL=
```

For the public dashboard service only:

```text
RABBITMQ_UI_URL=<your CloudAMQP management URL>
MONGO_EXPRESS_URL=
```

`MONGO_EXPRESS_URL` is best left empty on the free public demo, because Atlas Data Explorer requires authentication and is not a public browser page for anonymous reviewers.

## What the reviewer will be able to see

On the public Northflank URL:

- dashboard
- task CRUD
- RabbitMQ send button
- image upload
- Celery processing
- Swagger
- health
- metrics

Outside Northflank:

- RabbitMQ UI in CloudAMQP console
- MongoDB data in Atlas Data Explorer

## Step-by-step deployment

1. Push the repository to GitHub.
2. Create free accounts in:
   `Northflank`, `MongoDB Atlas`, `Upstash`, `CloudAMQP`.
3. Create:
   one Atlas free cluster, one Upstash Redis database, one CloudAMQP instance.
4. Copy their connection strings.
5. In Northflank create a new project.
6. Choose the free `Developer Sandbox`.
7. Create the first deployment service from GitHub repo.
8. Make it public.
9. Keep the default Dockerfile command.
10. Add all required environment variables.
11. Create the second deployment service from the same GitHub repo.
12. Make it private.
13. Override command with:
    `python start_combined_workers.py`
14. Add the same environment variables.
15. Deploy both services.
16. Open the public dashboard URL.
17. Verify:
    `/health`, task CRUD, RabbitMQ send, image upload, `Send small image`, `Check status`, `/docs`.

## Important limitation

This free setup is good for a portfolio demo, but not for real production:

- free limits are small
- some external consoles require login
- Flower is not included in the free two-service layout

For a reviewer demo, however, it is much simpler than trying to fit the full 4-service Render layout into a free plan.
