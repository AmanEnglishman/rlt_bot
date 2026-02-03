"""Telegram-бот для аналитики по видео."""
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from sqlalchemy import text
from database import async_session_maker, init_db
from sql_generator import SQLGenerator
from config import TELEGRAM_BOT_TOKEN

# Инициализация бота и диспетчера
bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()
sql_generator = SQLGenerator()


async def execute_sql_query(sql_query: str) -> int:
    """
    Выполняет SQL-запрос и возвращает результат как число.
    
    Args:
        sql_query: SQL-запрос для выполнения
        
    Returns:
        Результат запроса как целое число
    """
    async with async_session_maker() as session:
        try:
            result = await session.execute(text(sql_query))
            row = result.fetchone()
            if row is None:
                return 0
            # Берем первое значение из результата
            value = row[0]
            # Преобразуем в int, если это число
            if isinstance(value, (int, float)):
                return int(value)
            return int(value) if value else 0
        except Exception as e:
            raise Exception(f"Ошибка при выполнении SQL-запроса: {str(e)}")


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start."""
    await message.answer(
        "Привет! Я бот для аналитики по видео.\n\n"
        "Задай мне вопрос на русском языке, и я посчитаю нужную метрику.\n\n"
        "Примеры вопросов:\n"
        "• Сколько всего видео есть в системе?\n"
        "• Сколько видео у креатора с id 123 вышло с 1 ноября 2025 по 5 ноября 2025?\n"
        "• Сколько видео набрало больше 100000 просмотров?\n"
        "• На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
    )


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """Обработчик команды /help."""
    await message.answer(
        "Я умею отвечать на вопросы о видео и статистике.\n\n"
        "Просто напиши вопрос на русском языке, например:\n"
        "• Сколько всего видео есть в системе?\n"
        "• Сколько видео набрало больше 100000 просмотров?\n"
        "• На сколько просмотров в сумме выросли все видео 28 ноября 2025?\n"
        "• Сколько разных видео получали новые просмотры 27 ноября 2025?"
    )


@dp.message()
async def handle_message(message: types.Message):
    """Обработчик текстовых сообщений."""
    # Пропускаем команды
    if message.text and message.text.startswith('/'):
        return
    
    user_query = message.text.strip() if message.text else ""
    
    if not user_query:
        await message.answer("Пожалуйста, задай вопрос на русском языке.")
        return
    
    # Отправляем сообщение о том, что обрабатываем запрос
    processing_msg = await message.answer("Обрабатываю запрос...")
    
    try:
        # Генерируем SQL-запрос из естественного языка
        sql_query = await sql_generator.generate_sql(user_query)
        print(f"Сгенерированный SQL: {sql_query}")  # Логирование для отладки
        
        # Выполняем SQL-запрос
        result = await execute_sql_query(sql_query)
        
        # Отправляем результат
        await processing_msg.edit_text(f"Результат: {result}")
        
    except Exception as e:
        error_message = f"Произошла ошибка: {str(e)}"
        print(f"Ошибка при обработке запроса: {error_message}")  # Логирование ошибок
        await processing_msg.edit_text(error_message)


async def main():
    """Главная функция для запуска бота."""
    # Инициализируем базу данных
    await init_db()
    print("База данных инициализирована")
    
    # Запускаем бота
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
