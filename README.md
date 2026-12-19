# Suda Coffee Bot

Telegram-бот программы лояльности кофейни «Сюда»: **6 напитков — 7-й в подарок**. Клиент получает персональный ежедневный код, бариста подтверждает посещение, а бот хранит баллы и историю кодов в PostgreSQL.

**English summary:** Telegram loyalty bot for a coffee shop with Python, Aiogram, PostgreSQL, SQLAlchemy and Docker.

## Сценарии

### Клиент

- Регистрация по имени и контакту Telegram.
- Запрос персонального 6-значного кода на текущий день.
- Получение 1 балла после ввода корректного кода.
- Проверка баланса и правил акции.

### Бариста

- Доступ по `telegram_id`, сохранённому в таблице `baristas`.
- Проверка баллов клиента по имени и последним 4 цифрам телефона.
- Ввод кода за клиента.
- Списание 6 баллов при выдаче бесплатного напитка.

### Администратор

- Все функции бариста.
- Ручное начисление баллов.
- Добавление нового бариста через `/new_barista` или кнопку «Назначить бариста».

## Технический стек

Python, Aiogram 3, SQLAlchemy 2 (async), asyncpg, PostgreSQL, APScheduler, Docker Compose, pytest.

## Быстрый запуск в Docker

### 1. Клонирование и настройка

```bash
git clone https://github.com/lkazumin/suda_coffee_bot.git
cd suda_coffee_bot
cp .env.example .env  # Windows: copy .env.example .env
```

В `.env` замените значения:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
POSTGRES_PASSWORD=strong_local_password
DATABASE_URL=postgresql+asyncpg://postgres:strong_local_password@localhost:5432/coffee_bot_db
DB_PORT=5432
```

Для контейнера бота Compose автоматически заменяет хост БД на `db`; значение `DATABASE_URL` из примера предназначено для локального запуска.

### 2. Запуск

```bash
docker compose up --build -d
```

PostgreSQL проходит healthcheck перед запуском бота. Таблицы создаются автоматически через SQLAlchemy `create_all`.

### 3. Назначение первого администратора

Узнайте свой numeric Telegram ID и выполните, подставив его вместо `123456789`:

```bash
docker compose exec db psql -U postgres -d coffee_bot_db -c \
  "INSERT INTO baristas (telegram_id, is_admin) VALUES ('123456789', true) ON CONFLICT (telegram_id) DO UPDATE SET is_admin = true;"
```

После этого отправьте боту `/start`. Остальных бариста администратор добавляет через интерфейс.

### 4. Логи и остановка

```bash
docker compose logs -f bot
docker compose down
```

Данные PostgreSQL сохраняются в volume `postgres_data`. Команда `docker compose down -v` удалит базу и не нужна для обычной остановки.

## Локальный запуск без Docker для бота

Требуется запущенный PostgreSQL и созданная база `coffee_bot_db`:

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m suda_bot
```

Проверьте, что `DATABASE_URL` в `.env` указывает на доступный PostgreSQL. Можно также поднять только БД командой `docker compose up -d db`.

## Тесты

Тесты работают на SQLite in-memory и не обращаются к Telegram или PostgreSQL:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Проверяются формат 6-значных кодов, идемпотентность получения дневного кода и очистка старых кодов только у нужного пользователя.

## Структура

```text
.
├── suda_bot/
│   ├── handlers/
│   │   ├── user.py         # Регистрация и клиентские действия
│   │   └── barista.py      # Действия бариста и администратора
│   ├── config.py           # Переменные окружения
│   ├── database.py         # Async engine и инициализация таблиц
│   ├── models.py           # User, DailyCode, Barista
│   ├── scheduler.py        # Ежедневная очистка старых кодов
│   ├── utils.py            # Генерация и управление кодами
│   └── __main__.py         # Точка входа
├── tests/
├── .env.example
├── docker-compose.yml
└── requirements-dev.txt
```

## Ограничения текущей версии

- FSM использует `MemoryStorage`: незавершённые диалоги сбрасываются при перезапуске.
- Схема создаётся через `create_all`; миграции Alembic пока не настроены.
- Доступ бариста определяется записями в БД, первого администратора нужно добавить вручную.
- Это код рабочего Telegram-бота без опубликованных продуктовых метрик; статистика использования в репозитории не заявляется.
