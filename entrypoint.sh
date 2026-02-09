#!/bin/bash
set -e

echo "Ожидание готовности базы данных..."

# Функция для проверки подключения к БД
check_db() {
    python3 << EOF
import asyncio
import sys
from database import async_session_maker, init_db

async def check():
    try:
        await init_db()
        print('✓ База данных готова!')
        return True
    except Exception as e:
        print(f'✗ Ошибка подключения к БД: {e}', file=sys.stderr)
        return False

result = asyncio.run(check())
sys.exit(0 if result else 1)
EOF
}

# Ждем пока БД станет доступна
RETRIES=30
COUNTER=0
until check_db; do
    COUNTER=$((COUNTER + 1))
    if [ $COUNTER -ge $RETRIES ]; then
        echo "Ошибка: База данных не стала доступна за $RETRIES попыток"
        exit 1
    fi
    echo "База данных еще не готова, ждем... ($COUNTER/$RETRIES)"
    sleep 2
done

echo "Запуск приложения..."
exec "$@"
