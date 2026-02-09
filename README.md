# Telegram-бот для аналитики по видео

Telegram-бот для аналитики по видео на основе задач на естественном языке. Бот использует LLM для преобразования вопросов на русском языке в SQL-запросы к базе данных PostgreSQL.

## Технологии

- Python 3.8+
- PostgreSQL
- aiogram 3.x (асинхронный Telegram Bot API)
- SQLAlchemy 2.0 (асинхронный ORM)
- Google Gemini API (для генерации SQL-запросов)

## Установка

### Вариант 1: Docker (рекомендуется)

Самый простой способ - использовать Docker Compose:

1. Клонируйте репозиторий:
```bash
cd rlt_bot
```

2. Создайте файл `.env`:
```bash
cp env.example .env
```

3. Заполните `.env` файл с вашими токенами

4. Запустите все сервисы:
```bash
docker-compose up -d
```

5. Загрузите данные (поместите JSON файл в `data/data.json`):
```bash
docker-compose --profile loader up load_data
```

Подробная документация по Docker: [DOCKER.md](DOCKER.md)

### Вариант 2: Локальная установка

1. Клонируйте репозиторий или создайте проект:
```bash
cd rlt_bot
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # для Linux/Mac
# или
venv\Scripts\activate  # для Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Настройте PostgreSQL базу данных:

**Вариант 1: Использование Docker (рекомендуется)**
```bash
# Запустите PostgreSQL в Docker
docker-compose up -d

# База данных будет доступна на localhost:5432
# Пользователь: postgres, Пароль: postgres, База: video_analytics
```

**Вариант 2: Локальная установка PostgreSQL**
```bash
# Установите PostgreSQL (требуются права sudo)
sudo apt install postgresql postgresql-contrib

# Запустите сервис
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Создайте базу данных
sudo -u postgres createdb video_analytics

# Или через psql:
sudo -u postgres psql
CREATE DATABASE video_analytics;
\q
```

**Вариант 3: Удаленная база данных**
Просто укажите правильный `DATABASE_URL` в файле `.env`

5. Создайте файл `.env` на основе `env.example`:
```bash
cp env.example .env
```

6. Заполните `.env` файл:
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/video_analytics
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-pro
```

## Использование

### 1. Загрузка данных

Скачайте JSON-файл с данными и загрузите его в базу данных:

```bash
python load_data.py path/to/data.json
```

### 2. Запуск бота

```bash
python bot.py
```

### 3. Использование бота

Откройте Telegram и найдите вашего бота. Отправьте ему вопрос на русском языке, например:

- "Сколько всего видео есть в системе?"
- "Сколько видео у креатора с id 123 вышло с 1 ноября 2025 по 5 ноября 2025 включительно?"
- "Сколько видео набрало больше 100000 просмотров за всё время?"
- "На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
- "Сколько разных видео получали новые просмотры 27 ноября 2025?"

Бот вернет одно число - результат запроса.

## Структура проекта

```
rlt_bot/
├── bot.py                      # Основной файл Telegram-бота
├── config.py                   # Конфигурация приложения
├── database.py                 # Настройка базы данных
├── models.py                   # Модели SQLAlchemy
├── sql_generator.py            # Генератор SQL-запросов из естественного языка
├── load_data.py                # Скрипт загрузки данных из JSON
├── requirements.txt            # Зависимости проекта
├── env.example                 # Пример файла конфигурации
├── Dockerfile                  # Docker образ для приложения
├── docker-compose.yml          # Docker Compose конфигурация
├── entrypoint.sh               # Скрипт инициализации для Docker
├── .dockerignore               # Исключения для Docker build
├── DOCKER.md                   # Документация по Docker развертыванию
├── data/                       # Директория для JSON данных
└── README.md                   # Документация
```

## Структура базы данных

### Таблица `videos`
Итоговая статистика по каждому видео:
- `id` - идентификатор видео
- `creator_id` - идентификатор креатора
- `video_created_at` - дата и время публикации
- `views_count` - финальное количество просмотров
- `likes_count` - финальное количество лайков
- `comments_count` - финальное количество комментариев
- `reports_count` - финальное количество жалоб

### Таблица `video_snapshots`
Почасовые замеры статистики по каждому видео:
- `id` - идентификатор снапшота
- `video_id` - ссылка на видео
- `views_count`, `likes_count`, `comments_count`, `reports_count` - текущие значения
- `delta_views_count`, `delta_likes_count`, `delta_comments_count`, `delta_reports_count` - приращения
- `created_at` - время замера

## Получение токенов

### Telegram Bot Token
1. Откройте [@BotFather](https://t.me/botfather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте полученный токен в `.env`

### Gemini API Key
1. Зарегистрируйтесь на [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Создайте новый API ключ
3. Скопируйте ключ в `.env`
4. Или используйте токен, предоставленный в `env.example`

## Docker развертывание

Проект полностью готов к развертыванию через Docker Compose. Подробная документация: [DOCKER.md](DOCKER.md)

Быстрый старт:
```bash
# 1. Настройте .env файл
cp env.example .env
# Заполните TELEGRAM_BOT_TOKEN и GEMINI_API_KEY

# 2. Запустите все сервисы
docker-compose up -d

# 3. Загрузите данные (поместите JSON в data/data.json)
docker-compose --profile loader up load_data

# 4. Проверьте логи
docker-compose logs -f bot
```

## Примечания

- Бот работает асинхронно для всех операций (БД, API, Telegram)
- Каждый запрос обрабатывается независимо, контекст диалога не сохраняется
- Бот возвращает только одно число в ответе
- Для работы с датами используйте формат: "28 ноября 2025", "с 1 по 5 ноября 2025"
