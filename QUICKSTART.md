# Быстрый старт

## Проблема с PostgreSQL?

Если у вас возникла ошибка при создании базы данных, вот несколько решений:

### Решение 1: Docker (самый простой способ)

```bash
# Установите Docker (если еще не установлен)
sudo apt install docker.io docker-compose
sudo systemctl start docker
sudo usermod -aG docker $USER

# Перелогиньтесь или выполните:
newgrp docker

# Запустите PostgreSQL
docker-compose up -d

# Проверьте, что база запущена
docker ps
```

После этого обновите `.env` файл:
```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/video_analytics
```

### Решение 2: Локальная установка PostgreSQL

```bash
# Установите PostgreSQL
sudo apt install postgresql postgresql-contrib

# Запустите сервис
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Создайте базу данных
sudo -u postgres createdb video_analytics

# Установите пароль для пользователя postgres (опционально)
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'your_password';"
```

Обновите `.env`:
```env
DATABASE_URL=postgresql+asyncpg://postgres:your_password@localhost:5432/video_analytics
```

### Решение 3: Использовать готовую базу данных

Если у вас есть доступ к удаленной базе данных PostgreSQL, просто укажите правильный `DATABASE_URL` в `.env`.

## После настройки базы данных

1. Загрузите данные:
   ```bash
   python load_data.py путь/к/данным.json
   ```

2. Запустите бота:
   ```bash
   python bot.py
   ```
