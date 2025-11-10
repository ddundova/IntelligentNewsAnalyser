from app.database.database import Base, engine
from app.models.news_models import NewsArticle

def init_db():

    try:
        Base.metadata.create_all(bind=engine)

    except Exception as e:
        print(f"ГРЕШКА при създаване на базата: {e}")