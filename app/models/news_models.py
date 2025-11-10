from enum import Enum
from sqlalchemy import Column, String, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.database.database import Base

class NewsCategory(str, Enum):
    POLITICS = "Политика"
    SPORTS = "Спорт"
    TECHNOLOGY = "Технологии"
    BUSINESS = "Бизнес"
    HEALTH = "Здраве"
    ENTERTAINMENT = "Забавления"
    SCIENCE = "Наука"
    GENERAL = "Общи"

class NewsArticle(Base):

    __tablename__ = "news_articles"

    id = Column(String(50), primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    category = Column(String(50), nullable=False, index=True)
    source = Column(String(100), nullable=False, index=True)
    author = Column(String(100), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=False, index=True)
    url = Column(String(500), nullable=False, unique=True)
    keywords = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def get_summary(self, max_length: int = 150) -> str:
        if len(self.content) <= max_length:
            return self.content
        else:
            return self.content[:max_length] + "..."

    def get_reading_time(self) -> int:
        words = self.content.split()
        word_count = len(words)
        reading_time = max(1, word_count // 200)
        return reading_time

    def display_info(self) -> str:
        return f"'{self.title}' - {self.category.value} - {self.source} - {self.get_reading_time()} мин."
    