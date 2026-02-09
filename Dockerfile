FROM python:3.12-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копируем файлы зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY . .

# Копируем и делаем исполняемым entrypoint скрипт
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Создаем директорию для данных
RUN mkdir -p /app/data

# Переменные окружения по умолчанию (будут переопределены через docker-compose)
ENV PYTHONUNBUFFERED=1

# Используем entrypoint для инициализации БД перед запуском
ENTRYPOINT ["/entrypoint.sh"]

# Команда по умолчанию (будет переопределена в docker-compose)
CMD ["python", "bot.py"]
