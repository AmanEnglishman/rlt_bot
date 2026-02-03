"""Скрипт для загрузки данных из JSON в базу данных."""
import asyncio
import json
from datetime import datetime
from database import async_session_maker, init_db, close_db
from models import Video, VideoSnapshot


def parse_datetime(date_str: str) -> datetime:
    """Парсинг строки даты в datetime объект."""
    # Пробуем разные форматы
    formats = [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Не удалось распарсить дату: {date_str}")


async def load_videos_from_json(json_file_path: str):
    """Загрузка видео и снапшотов из JSON файла в базу данных."""
    print(f"Загрузка данных из {json_file_path}...")
    
    # Читаем JSON файл
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Поддерживаем два формата: массив videos или объект с ключом videos
    if isinstance(data, list):
        videos_data = data
    else:
        videos_data = data.get('videos', [])
    
    print(f"Найдено видео: {len(videos_data)}")
    
    async with async_session_maker() as session:
        total_videos = 0
        total_snapshots = 0
        
        for video_data in videos_data:
            # Создаем объект Video
            video = Video(
                id=video_data['id'],
                creator_id=video_data['creator_id'],
                video_created_at=parse_datetime(video_data['video_created_at']),
                views_count=video_data.get('views_count', 0),
                likes_count=video_data.get('likes_count', 0),
                comments_count=video_data.get('comments_count', 0),
                reports_count=video_data.get('reports_count', 0),
            )
            
            # Добавляем видео в сессию
            session.add(video)
            total_videos += 1
            
            # Обрабатываем снапшоты
            snapshots_data = video_data.get('snapshots', [])
            for snapshot_data in snapshots_data:
                snapshot = VideoSnapshot(
                    video_id=video.id,
                    views_count=snapshot_data.get('views_count', 0),
                    likes_count=snapshot_data.get('likes_count', 0),
                    comments_count=snapshot_data.get('comments_count', 0),
                    reports_count=snapshot_data.get('reports_count', 0),
                    delta_views_count=snapshot_data.get('delta_views_count', 0),
                    delta_likes_count=snapshot_data.get('delta_likes_count', 0),
                    delta_comments_count=snapshot_data.get('delta_comments_count', 0),
                    delta_reports_count=snapshot_data.get('delta_reports_count', 0),
                    created_at=parse_datetime(snapshot_data['created_at']),
                )
                session.add(snapshot)
                total_snapshots += 1
            
            # Коммитим батчами для оптимизации
            if total_videos % 100 == 0:
                await session.commit()
                print(f"Загружено видео: {total_videos}, снапшотов: {total_snapshots}")
        
        # Финальный коммит
        await session.commit()
        print(f"Загрузка завершена! Всего видео: {total_videos}, снапшотов: {total_snapshots}")


async def main():
    """Главная функция."""
    import sys
    
    if len(sys.argv) < 2:
        print("Использование: python load_data.py <путь_к_json_файлу>")
        sys.exit(1)
    
    json_file_path = sys.argv[1]
    
    try:
        # Инициализируем базу данных
        await init_db()
        print("База данных инициализирована")
        
        # Загружаем данные
        await load_videos_from_json(json_file_path)
        
    except Exception as e:
        print(f"Ошибка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
