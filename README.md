# 🔗 URL Shortener

Сокращатель ссылок с аналитикой. REST API на FastAPI для портфолио.

## 📋 Описание

URL Shortener - это REST API сервис для создания коротких ссылок с возможностью:
- Анонимного и авторизованного создания ссылок
- Кастомных алиасов (коротких кодов)
- Отслеживания статистики переходов
- Установки срока действия ссылок
- Rate limiting для защиты от злоупотреблений
- Автоматической очистки просроченных ссылок

## 🛠 Стек технологий

- **FastAPI** + **Pydantic v2** - современный веб-фреймворк
- **PostgreSQL** + **asyncpg** + **SQLAlchemy 2.0** - асинхронная работа с БД
- **Alembic** - миграции базы данных
- **Redis** - rate limiting и брокер сообщений
- **Celery** - фоновые задачи (очистка просроченных ссылок)
- **JWT** - аутентификация пользователей
- **pytest** + **httpx** - асинхронные тесты
- **Docker** + **docker-compose** - контейнеризация

## 🚀 Быстрый старт

### Предварительные требования

- Python 3.10+
- Docker и docker-compose
- Или PostgreSQL и Redis локально

### Установка и запуск

```bash
# 1. Клонируйте репозиторий
git clone https://github.com/Arion-5/url-shortener.git
cd url-shortener

# 2. Создайте виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Установите зависимости
pip install -r requirements.txt

# 4. Запустите инфраструктуру (PostgreSQL + Redis)
docker-compose up -d

# 5. Примените миграции
alembic upgrade head

# 6. Запустите приложение
uvicorn app.main:app --reload

# 7. Откройте документацию
# http://127.0.0.1:8000/docs