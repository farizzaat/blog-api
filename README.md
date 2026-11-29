# Blog API

Django REST API project for a blog application with custom JWT header authentication (`X-Access-Token`, `X-Refresh-Token`), **Redis** caching, and **Celery** background task processing.

## Стек технологий

* **Backend:** Python, Django, Django REST Framework
* **Аутентификация:** JWT (`X-Access-Token`, `X-Refresh-Token`, `Authorization: Bearer <token>`)
* **Кэширование и брокер задач:** Redis
* **Асинхронные задачи:** Celery

## Основные эндпоинты

Базовый адрес при локальном запуске: `http://127.0.0.1:8000`

### Авторизация (`/api/auths/v1`)

* `POST /api/auths/v1/users/login` — вход в систему; возвращает `X-Access-Token` и `X-Refresh-Token` в заголовках ответа.
* `GET /api/auths/v1/users/me` — получение профиля текущего пользователя (требуется `Authorization: Bearer <X-Access-Token>`).
* `PATCH /api/auths/v1/users/me` — частичное обновление профиля текущего пользователя (требуется `Authorization: Bearer <X-Access-Token>`).
* `POST /api/auths/v1/token/refresh` — обновление токенов по `refresh`-токену.

### Блог (`/api/blog/v1`)

* `GET /api/blog/v1/categories` — получение списка категорий.
* `GET /api/blog/v1/tags` — получение списка тегов.
* `GET /api/blog/v1/posts` — получение списка постов.
* `POST /api/blog/v1/posts` — создание поста (требуется `Authorization: Bearer <X-Access-Token>`, в теле запроса передаётся существующий ID категории `category` / `category_id`).
* `GET /api/blog/v1/posts/<id>` — получение детальной информации о посте по его `id`.
* `PATCH /api/blog/v1/posts/<id>` — частичное обновление поста по его `id` (требуется `Authorization: Bearer <X-Access-Token>`).

## Локальный запуск

1. Клонируйте репозиторий и перейдите в директорию проекта:
   ```bash
   git clone <URL_РЕПОЗИТОРИЯ>
   cd blog-api