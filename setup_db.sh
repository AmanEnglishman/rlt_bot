#!/bin/bash
# Скрипт для настройки базы данных PostgreSQL

echo "=== Настройка базы данных PostgreSQL ==="

# Проверяем наличие Docker
if command -v docker &> /dev/null; then
    echo "✓ Docker найден"
    echo ""
    echo "Запускаем PostgreSQL через Docker..."
    docker-compose up -d
    echo ""
    echo "Ожидаем запуск базы данных..."
    sleep 5
    echo "✓ База данных должна быть готова!"
    echo ""
    echo "Проверьте подключение:"
    echo "DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/video_analytics"
else
    echo "Docker не установлен."
    echo ""
    echo "Варианты установки PostgreSQL:"
    echo ""
    echo "1. Установить Docker (рекомендуется):"
    echo "   sudo apt install docker.io docker-compose"
    echo "   sudo systemctl start docker"
    echo "   sudo usermod -aG docker $USER"
    echo "   # Затем перелогиньтесь и запустите: docker-compose up -d"
    echo ""
    echo "2. Установить PostgreSQL локально:"
    echo "   sudo apt install postgresql postgresql-contrib"
    echo "   sudo systemctl start postgresql"
    echo "   sudo -u postgres createdb video_analytics"
    echo ""
    echo "3. Использовать удаленную базу данных:"
    echo "   Укажите DATABASE_URL в файле .env"
fi
