# Cloudinary і Render

## Коли вмикати Cloudinary

`Cloudinary` потрібен у двох випадках:

- коли фото мають пережити `redeploy`
- коли треба показати в портфоліо зовнішнє `object storage`, а не лише локальну папку `media/`

Якщо `OBJECT_STORAGE_MODE=local`, завантаження і обробка працюють, але файли зберігаються тільки в локальному середовищі.

## Як увімкнути Cloudinary

### Крок 1. Створити акаунт

Зареєструватися на [Cloudinary](https://cloudinary.com/).

### Крок 2. Знайти `CLOUDINARY_URL`

У Cloudinary Dashboard є рядок такого формату:

```env
cloudinary://<api_key>:<api_secret>@<cloud_name>
```

Саме його треба вставити в `.env`.

### Крок 3. Заповнити `.env`

```env
OBJECT_STORAGE_MODE=cloudinary
CLOUDINARY_URL=cloudinary://<api_key>:<api_secret>@<cloud_name>
CLOUDINARY_FOLDER=fastapi-portfolio
```

`CLOUDINARY_FOLDER` це папка, у якій Cloudinary зберігатиме фото цього проєкту.

### Крок 4. Перезапустити проєкт

```powershell
.\down.ps1
.\up.ps1
```

Після перезапуску API почне:

- зберігати нові завантаження в Cloudinary
- відправляти туди оброблені `small` і `large` результати

## Як перевірити Cloudinary через VS Code термінал

### 1. Перевірити, що стек запущений

```powershell
docker ps
```

У списку мають бути `api`, `celery`, `rabbitmq`, `redis`, `mongo`.

### 2. Перевірити health endpoint

```powershell
curl http://127.0.0.1:8000/health
```

Очікування: `status = ok`.

### 3. Перевірити, що dashboard відкривається

```powershell
start http://127.0.0.1:8000/dashboard
```

## Як перевірити Cloudinary у браузері покроково

### Крок 1. Відкрити dashboard

Відкрити:

- `http://127.0.0.1:8000/dashboard`

### Крок 2. Завантажити нове фото

У блоці `Обробка зображень Celery`:

1. Натиснути `Choose file`
2. Обрати власне фото `jpg`, `png` або `webp`
3. Натиснути `Upload photo`

Після цього:

- у `uploadResult` з'явиться `image_path`
- нове фото стане активним для обох черг
- старий `task id` очиститься

### Крок 3. Відправити фото в обробку

Для швидкої перевірки:

1. Натиснути `Send small image`
2. Дочекатися появи нового `task id`
3. Натиснути `Check status`

Для watermark:

1. За потреби змінити `largeWatermarkText`
2. Натиснути `Send large image`
3. Натиснути `Check status`

### Крок 4. Перевірити результат

Ознаки правильної роботи:

- у `imageResult` є `state = SUCCESS`
- у `imageResult.result.output_url` є посилання на результат
- у блоці `Результат обробки` видно саме оброблену картинку
- в `Історія обробки зображень` видно новий запис

### Крок 5. Перевірити, що файл справді в Cloudinary

Успішна Cloudinary-інтеграція має такі ознаки:

- `storage_provider = cloudinary`
- `storage_url` не порожній
- посилання виглядає як `https://res.cloudinary.com/...`

Додатково можна:

1. відкрити Cloudinary Dashboard
2. перейти в `Media Library`
3. знайти папку `fastapi-portfolio`
4. перевірити папки `upload/` і `processed/`

## Що робити, якщо Cloudinary не спрацював

Перевірити по черзі:

1. чи встановлено `OBJECT_STORAGE_MODE=cloudinary`
2. чи не має помилки в `CLOUDINARY_URL`
3. чи був зроблений `.\down.ps1` і `.\up.ps1` після зміни `.env`
4. чи є в `imageResult` або `Історія обробки зображень` поле `storage_provider`

Якщо `storage_provider = local-fallback`, це означає, що проєкт не зміг завантажити файл у Cloudinary і тимчасово зберіг результат локально.

## Як підготувати деплой на Render

У проєкті вже є `render.yaml`.

### Що потрібно підготувати

- `MongoDB Atlas` або іншу зовнішню MongoDB
- зовнішній `Redis`
- зовнішній `RabbitMQ`
- `Cloudinary` для постійного зберігання фото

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

Для production краще використовувати `Cloudinary`, тому що локальні файли на Render не призначені для постійного зберігання після `redeploy`.
