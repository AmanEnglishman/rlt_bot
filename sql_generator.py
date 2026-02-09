"""Модуль для генерации SQL-запросов из естественного языка с помощью LLM."""
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL


# Описание схемы базы данных для промпта
SCHEMA_DESCRIPTION = """
База данных содержит две таблицы:

1. Таблица 'videos' (итоговая статистика по видео):
   - id (String) - идентификатор видео
   - creator_id (String) - идентификатор креатора
   - video_created_at (DateTime) - дата и время публикации видео
   - views_count (BigInteger) - финальное количество просмотров
   - likes_count (BigInteger) - финальное количество лайков
   - comments_count (BigInteger) - финальное количество комментариев
   - reports_count (BigInteger) - финальное количество жалоб
   - created_at (DateTime) - служебное поле
   - updated_at (DateTime) - служебное поле

2. Таблица 'video_snapshots' (почасовые замеры по ролику):
   - id (Integer) - идентификатор снапшота
   - video_id (String) - ссылка на соответствующее видео (FK к videos.id)
   - views_count (BigInteger) - текущее количество просмотров на момент замера
   - likes_count (BigInteger) - текущее количество лайков на момент замера
   - comments_count (BigInteger) - текущее количество комментариев на момент замера
   - reports_count (BigInteger) - текущее количество жалоб на момент замера
   - delta_views_count (BigInteger) - приращение просмотров с прошлого замера
   - delta_likes_count (BigInteger) - приращение лайков с прошлого замера
   - delta_comments_count (BigInteger) - приращение комментариев с прошлого замера
   - delta_reports_count (BigInteger) - приращение жалоб с прошлого замера
   - created_at (DateTime) - время замера (раз в час)
   - updated_at (DateTime) - служебное поле

Важные моменты:
- Для работы с датами используй функции PostgreSQL: DATE(), TO_DATE(), BETWEEN
- Даты в формате: 'YYYY-MM-DD' или 'YYYY-MM-DD HH:MM:SS'
- Для фильтрации по датам используй DATE(created_at) или DATE(video_created_at)
- При работе с приращениями используй поле delta_* из таблицы video_snapshots
- Всегда возвращай только одно число (COUNT, SUM, или другое агрегирующее значение)
"""


PROMPT_TEMPLATE = f"""
Ты - эксперт по SQL и базе данных PostgreSQL. Твоя задача - преобразовать вопрос на русском языке в SQL-запрос.

{SCHEMA_DESCRIPTION}

Правила:
1. Генерируй ТОЛЬКО SQL-запрос без дополнительных объяснений
2. Запрос должен возвращать одно число (результат COUNT, SUM, или другой агрегации)
3. Используй правильный синтаксис PostgreSQL
4. Для работы с датами используй функции DATE() или TO_DATE()
5. Не используй LIMIT, если не указано явно
6. Запрос должен быть валидным SQL

Примеры:
Вопрос: "Сколько всего видео есть в системе?"
SQL: SELECT COUNT(*) FROM videos;

Вопрос: "Сколько видео у креатора с id 123 вышло с 1 ноября 2025 по 5 ноября 2025 включительно?"
SQL: SELECT COUNT(*) FROM videos WHERE creator_id = '123' AND DATE(video_created_at) BETWEEN '2025-11-01' AND '2025-11-05';

Вопрос: "Сколько видео набрало больше 100000 просмотров за всё время?"
SQL: SELECT COUNT(*) FROM videos WHERE views_count > 100000;

Вопрос: "На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
SQL: SELECT COALESCE(SUM(delta_views_count), 0) FROM video_snapshots WHERE DATE(created_at) = '2025-11-28';

Вопрос: "Сколько разных видео получали новые просмотры 27 ноября 2025?"
SQL: SELECT COUNT(DISTINCT video_id) FROM video_snapshots WHERE DATE(created_at) = '2025-11-27' AND delta_views_count > 0;

Теперь преобразуй следующий вопрос в SQL:
"""


class SQLGenerator:
    """Класс для генерации SQL-запросов из естественного языка."""
    
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL)
    
    async def generate_sql(self, user_query: str) -> str:
        """
        Генерирует SQL-запрос из вопроса на естественном языке.
        
        Args:
            user_query: Вопрос пользователя на русском языке
            
        Returns:
            SQL-запрос в виде строки
        """
        full_prompt = (
            "Ты эксперт по SQL и PostgreSQL. Генерируй только валидный SQL-запрос без дополнительных объяснений.\n\n"
            + PROMPT_TEMPLATE
            + f"\nВопрос: {user_query}\nSQL:"
        )
        
        try:
            # Gemini API синхронный, но мы можем обернуть в executor для асинхронности
            import asyncio
            
            def generate():
                return self.model.generate_content(
                    full_prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.1,
                        max_output_tokens=500,
                    )
                )
            
            response = await asyncio.to_thread(generate)
            
            # Получаем текст из ответа
            if hasattr(response, 'text'):
                sql_query = response.text.strip()
            elif hasattr(response, 'candidates') and response.candidates:
                sql_query = response.candidates[0].content.parts[0].text.strip()
            else:
                raise Exception("Не удалось получить ответ от Gemini API")
            
            # Очищаем SQL от возможных markdown форматирования
            if sql_query.startswith("```sql"):
                sql_query = sql_query[6:]
            if sql_query.startswith("```"):
                sql_query = sql_query[3:]
            if sql_query.endswith("```"):
                sql_query = sql_query[:-3]
            sql_query = sql_query.strip()
            
            # Убираем точку с запятой в конце, если есть
            if sql_query.endswith(';'):
                sql_query = sql_query[:-1]
            
            return sql_query
            
        except Exception as e:
            raise Exception(f"Ошибка при генерации SQL: {str(e)}")
