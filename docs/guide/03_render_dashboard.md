# Render: public dashboard with minimum friction

## Goal

Deploy the project so the public Render URL opens the dashboard immediately and the first review flow works without extra local setup.

## What the current `render.yaml` already contains

This repository already includes a Blueprint file named `render.yaml`.

It defines:

- one public web service for the dashboard: `fastapi-portfolio-dashboard`
- one web service for Flower: `fastapi-portfolio-flower`
- one Celery worker: `fastapi-portfolio-celery`
- one RabbitMQ consumer worker: `fastapi-portfolio-rabbit-consumer`
- one shared environment group: `fastapi-portfolio-shared`

## Easiest deployment path

### 1. Push the repository

```powershell
git add .
git commit -m "Prepare Render deployment"
git push
```

### 2. Prepare the minimum required external URLs

This project does not create MongoDB, Redis, or RabbitMQ for you inside `render.yaml`, so prepare these values first:

```text
MONGO_URL
REDIS_URL
RABBITMQ_URL
CELERY_BROKER_URL
CELERY_RESULT_BACKEND
```

### 3. Open Render Dashboard

Go to [Render Dashboard](https://dashboard.render.com/).

### 4. Create a Blueprint

In Render:

1. Click `New`
2. Click `Blueprint`
3. Connect your GitHub repository
4. Select branch `main`
5. Confirm that `Blueprint Path` points to `render.yaml`

### 5. Review the resources Render will create

Render should show the services listed in `render.yaml`.

For the first deploy, do not change the service names.

### 6. Fill the environment variables

In the shared group `fastapi-portfolio-shared`, fill these values:

```text
MONGO_URL
REDIS_URL
RABBITMQ_URL
CELERY_BROKER_URL
CELERY_RESULT_BACKEND
```

### 7. Keep the first deploy simple

If you want only the dashboard visible to a reviewer, leave these empty:

```text
FLOWER_UI_URL=
RABBITMQ_UI_URL=
MONGO_EXPRESS_URL=
```

The dashboard will hide those buttons automatically.

### 8. Deploy the Blueprint

Click `Deploy Blueprint` and wait until:

- dashboard web service becomes `Live`
- worker services become `Started`

### 9. Open the public URL

Share the dashboard service URL:

```text
https://<your-fastapi-portfolio-dashboard>.onrender.com/
```

The root URL redirects to:

```text
/dashboard
```

## Simplest first check after deploy

1. Open `/health`
2. Open `/dashboard`
3. Create one task
4. Send one RabbitMQ message
5. Send one `small image` task
6. Click `Check status`

If these steps work, the main reviewer flow is ready.

## Add Cloudinary only as a second step

For the very first deploy, you can leave image storage local.

If you need uploaded and processed images to survive redeploys, add:

```text
OBJECT_STORAGE_MODE=cloudinary
CLOUDINARY_URL=cloudinary://<api_key>:<api_secret>@<cloud_name>
CLOUDINARY_FOLDER=fastapi-portfolio
```

Then redeploy and verify that image history contains:

- `storage_provider = cloudinary`
- `storage_url` with `https://res.cloudinary.com/...`

## Practical advice

- First deploy the project with only the required secret URLs.
- Do not make infrastructure pages public until the dashboard flow works.
- Add Cloudinary only after the basic deploy is green.
- If the first deploy fails, open Render logs for the web service and the Celery worker first.
