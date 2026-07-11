# Render: public dashboard only

## Goal

Deploy the project so the public Render URL opens the dashboard immediately, without exposing local-only infrastructure links by default.

## Public behavior

The web service root URL:

```text
/
```

redirects to:

```text
/dashboard
```

This is the URL you can show to a teacher or reviewer.

## Deploy steps

### 1. Push the repository

```powershell
git add .
git commit -m "Prepare dashboard deployment"
git push
```

### 2. Create the Render services

Use the repository `render.yaml`.

It defines:

- one public web service for the dashboard: `fastapi-portfolio-dashboard`
- one optional public web service for Flower
- one worker for Celery
- one worker for RabbitMQ consumer

### 3. Fill required environment variables

Required:

```text
MONGO_URL
REDIS_URL
RABBITMQ_URL
CELERY_BROKER_URL
CELERY_RESULT_BACKEND
```

Optional for image persistence:

```text
OBJECT_STORAGE_MODE=cloudinary
CLOUDINARY_URL=cloudinary://<api_key>:<api_secret>@<cloud_name>
CLOUDINARY_FOLDER=fastapi-portfolio
```

## Keep only dashboard public

If you want the public dashboard without infrastructure buttons, set:

```text
RABBITMQ_UI_URL=
MONGO_EXPRESS_URL=
FLOWER_UI_URL=
```

In that case the dashboard hides those buttons automatically.

## If you want Flower visible too

Deploy the Flower web service from `render.yaml` and put its public URL into:

```text
FLOWER_UI_URL=https://<your-flower-service>.onrender.com
```

## Cloudinary check

After deploy:

1. Open the dashboard
2. Upload an image
3. Run a small or large image task
4. Wait for `SUCCESS`
5. Open image history
6. Confirm that `storage_provider` is `cloudinary`
7. Open the storage link

## Final public URL

Share this:

```text
https://<your-fastapi-portfolio-dashboard>.onrender.com/
```

It opens the dashboard directly.
