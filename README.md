# Blog API

Django REST API project for a blog application.

## ERD

![Entity Relationship Diagram](docs/erd.png)

## Screenshots / Скриншоты админ-панели

### 1. Кастомный дашборд
![Дашборд](docs/screenshots/dashboard.png)

### 2. Список постов с фильтрами
![Список постов](docs/screenshots/posts-lists.png)

### 3. Страница редактирования поста
![Редактирование поста](docs/screenshots/post-edit.png)

### 4. Список пользователей
![Список пользователей](docs/screenshots/users-list.png)

# Blog API

REST API для блоговой платформы на **Django**, с JWT-аутентификацией через кастомные заголовки, кэшированием в **Redis** и обработкой фоновых задач через **Celery**.

## Стек технологий

* **Backend:** Python, Django
* **Аутентификация:** JWT (`X-Access-Token`, `X-Refresh-Token`, `Authorization: Bearer <token>`)
* **Кэширование и брокер задач:** Redis
* **Асинхронные задачи:** Celery

## Структура и основные эндпоинты

Базовый адрес при локальном запуске: `http://127.0.0.1:8000`

### Авторизация (`/api/auths/v1`)

* `POST /api/auths/v1/users/login` — вход в систему. Возвращает токены в заголовках ответа `X-Access-Token` и `X-Refresh-Token`.
* `GET /api/auths/v1/users/me` — получение данных текущего пользователя (требуется `Authorization: Bearer <X-Access-Token>`).
* `PATCH /api/auths/v1/users/me` — частичное обновление профиля текущего пользователя (требуется `Authorization: Bearer <X-Access-Token>`).
* `POST /api/auths/v1/token/refresh` — обновление пары токенов по `refresh`-токену.

### Блог (`/api/blog/v1`)

* `GET /api/blog/v1/categories` — получение списка категорий.
* `GET /api/blog/v1/tags` — получение списка тегов.
* `GET /api/blog/v1/posts` — получение списка постов.
* `POST /api/blog/v1/posts` — создание нового поста (требуется `Authorization: Bearer <X-Access-Token>`, в теле запроса передаётся существующий `category` / `category_id`).
* `GET /api/blog/v1/posts/<id>` — получение детальной информации о посте по его `id`.
* `PATCH /api/blog/v1/posts/<id>` — частичное обновление поста по его `id` (требуется `Authorization: Bearer <X-Access-Token>`).

## Локальный запуск

1. Клонируйте репозиторий и перейдите в папку проекта:
   ```bash
   git clone <URL_РЕПОЗИТОРИЯ>
   cd blog-api