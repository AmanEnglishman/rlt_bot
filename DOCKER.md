# Docker развертывание

Проект полностью готов к развертыванию через Docker Compose.

## Быстрый старт

### 1. Подготовка

Создайте файл `.env` на основе `env.example`:
```bash
cp env.example .env
```

Заполните необходимые переменные в `.env`:
```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-pro
```

### 2. Запуск всего стека

```bash
# Запуск PostgreSQL и бота
docker-compose up -d

# Просмотр логов
docker-compose logs -f bot

# Остановка
docker-compose down
```

### 3. Загрузка данных

Поместите JSON файл с данными в директорию `data/` и назовите его `data.json`:

```bash
# Скопируйте ваш JSON файл
cp путь/к/вашему/файлу.json data/data.json

# Загрузите данные в базу
docker-compose --profile loader up load_data

# Или вручную через контейнер
docker-compose exec bot python load_data.py /app/data/data.json
```

## Структура сервисов

### postgres
- PostgreSQL 15 база данных
- Порт: 5432
- Пользователь: postgres
- Пароль: postgres
- База данных: video_analytics

### bot
- Telegram бот
- Автоматически инициализирует БД при запуске
- Перезапускается при сбоях
- Логи доступны через `docker-compose logs bot`

### load_data (профиль loader)
- Сервис для загрузки данных из JSON
- Запускается отдельно: `docker-compose --profile loader up load_data`

## Полезные команды

```bash
# Пересобрать образы
docker-compose build

# Перезапустить сервисы
docker-compose restart

# Просмотр статуса
docker-compose ps

# Просмотр логов конкретного сервиса
docker-compose logs -f bot
docker-compose logs -f postgres

# Выполнить команду в контейнере бота
docker-compose exec bot python load_data.py /app/data/data.json

# Подключиться к базе данных
docker-compose exec postgres psql -U postgres -d video_analytics

# Остановить и удалить все (включая volumes)
docker-compose down -v
```

## Разработка

Для разработки можно использовать `docker-compose.override.yml`:

```bash
cp docker-compose.override.yml.example docker-compose.override.yml
```

Это позволит монтировать код локально для быстрой разработки без пересборки образа.

## Переменные окружения

Все переменные окружения настраиваются через `.env` файл или через `environment` секцию в `docker-compose.yml`.

### Обязательные переменные:
- `TELEGRAM_BOT_TOKEN` - токен Telegram бота
- `GEMINI_API_KEY` - API ключ Gemini

### Опциональные переменные:
- `DATABASE_URL` - URL базы данных (по умолчанию используется внутренний)
- `GEMINI_MODEL` - модель Gemini (по умолчанию gemini-pro)

## Troubleshooting

### Бот не запускается
1. Проверьте логи: `docker-compose logs bot`
2. Убедитесь, что `.env` файл заполнен правильно
3. Проверьте, что PostgreSQL запущен: `docker-compose ps`

### Ошибка подключения к БД
1. Убедитесь, что сервис `postgres` здоров: `docker-compose ps`
2. Проверьте логи PostgreSQL: `docker-compose logs postgres`
3. Попробуйте пересоздать контейнеры: `docker-compose down && docker-compose up -d`

### Данные не загружаются
1. Убедитесь, что файл `data/data.json` существует
2. Проверьте формат JSON файла
3. Посмотрите логи загрузки: `docker-compose logs load_data`
