# test_all_news.py
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from database.database import SessionLocal
from services.news_service import NewsService


def test_all_news():
    print("🧪 Тествам всички новини...")

    db = SessionLocal()
    news_service = NewsService()

    try:
        # Тестваме пагинацията
        result = news_service.get_all_news_paginated(db, page=1, per_page=10)

        print(f"📊 Резултат от пагинация:")
        print(f"   - Новини: {len(result['news'])}")
        print(f"   - Страница: {result['current_page']}/{result['total_pages']}")
        print(f"   - Общо: {result['total_news']}")
        print(f"   - Има предишна: {result['has_prev']}")
        print(f"   - Има следваща: {result['has_next']}")

        # Тестваме наличните категории
        categories = news_service.get_available_categories(db)
        print(f"🏷️ Налични категории: {categories}")

    except Exception as e:
        print(f"❌ Грешка: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    test_all_news()