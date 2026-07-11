# Cloudinary і Render

## Коли вмикати Cloudinary

`Cloudinary` варто вмикати тоді, коли потрібно:

- зберігати фото не лише локально
- не втрачати фото після redeploy
- показати в портфоліо зовнішнє object storage

## Як увімкнути Cloudinary

### Крок 1. Створити акаунт

Зареєструватися на [Cloudinary](https://cloudinary.com/).

### Крок 2. Взяти `CLOUDINARY_URL`

У кабінеті буде рядок такого формату:

```env
cloudinary://<api_key>:<api_secret>@<cloud_name>
```

### Крок 3. Заповнити `.env`

```env
OBJECT_STORAGE_MODE=cloudinary
CLOUDINARY_URL=cloudinary://<api_key>:<api_secret>@<cloud_name>
CLOUDINARY_FOLDER=fastapi-portfolio
```

### Крок 4. Перезапустити стек

```powershell
.\down.ps1
.\up.ps1
```

## Як перевірити Cloudinary у браузері

1. Відкрити `dashboard`
2. Завантажити нове зображення
3. Відправити його в `small` або `large` queue
4. Дочекатися `SUCCESS`
5. Відкрити блок `Історія обробки зображень`
6. Натиснути `Відкрити копію в сховищі`
7. За потреби відкрити `Media Library` у кабінеті Cloudinary

Ознаки правильної роботи:

- `storage_provider = cloudinary`
- у відповіді є зовнішній `storage_url`
- зображення відкривається з `https://res.cloudinary.com/...`

## Як підготувати деплой на Render

У проєкті вже є `render.yaml`.

### Що потрібно підготувати

- `MongoDB Atlas` або іншу зовнішню MongoDB
- зовнішній `Redis`
- зовнішній `RabbitMQ`
- за бажанням `Cloudinary`

### Які env-змінні заповнити

- `MONGO_URL`
- `DATABASE_NAME`
- `REDIS_URL`
- `RABBITMQ_URL`
- `CELERY_BROKER_URL`
- `CELERY_RESULT_BACKEND`
- `OBJECT_STORAGE_MODE`
- `CLOUDINARY_URL`
- `CLOUDINARY_FOLDER`
- `FLOWER_UI_URL`
- `RABBITMQ_UI_URL`
- `MONGO_EXPRESS_URL`

### Порядок деплою

1. Запушити репозиторій на GitHub
2. Створити новий сервіс у Render
3. Імпортувати репозиторій
4. Дозволити Render прочитати `render.yaml`
5. Заповнити env-змінні
6. Запустити deploy
7. Перевірити `/health`
8. Перевірити `/dashboard`

## Важливо

Для production краще використовувати `Cloudinary`, тому що локальні файли на Render не призначені для постійного зберігання після redeploy.
