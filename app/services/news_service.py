import math

from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.news_models import NewsArticle
from app.services.ai_service import AIService
from app.services.api_service import APIService
import uuid
import asyncio
from datetime import datetime
from typing import List, Dict

class NewsService:
    def __init__(self):
        self.ai_service = AIService()
        self.api_service = APIService()

    async def analyze_and_save_news(self, db: Session, news_data: Dict) -> NewsArticle:
        try:
            news_id = f"news_{str(uuid.uuid4())[:8]}"

            category_task = self.ai_service.classify_news(news_data["title"], news_data["content"])
            summary_task = self.ai_service.generate_summary(news_data["content"])
            sentiment_task = self.ai_service.analyze_sentiment(news_data["content"])
            keywords_task = self.ai_service.extract_keywords(news_data["content"])

            category, summary, sentiment, keywords = await asyncio.gather(
                category_task, summary_task, sentiment_task, keywords_task
            )

            news_article = NewsArticle(
                id=news_id,
                title=news_data["title"],
                content=news_data["content"],
                summary=summary,
                category=category,
                source=news_data["source"],
                url=news_data["url"],
                keywords=keywords,
                published_at=news_data["published_at"]
            )
            db.add(news_article)
            db.commit()
            db.refresh(news_article)

            return news_article
        except Exception as e:
            db.rollback()
            raise e

    async def fetch_new_news(self, db: Session) -> List[NewsArticle]:
        try:
            raw_news = await self.api_service.fetch_news()

            saved_articles = []

            for news_item in raw_news:
                try:
                    existing_article = db.query(NewsArticle).filter(
                        NewsArticle.url == news_item["url"]
                    ).first()

                    if existing_article:
                        continue

                    article = await self.analyze_and_save_news(db, news_item)
                    saved_articles.append(article)
                except Exception as e:
                    continue
            return saved_articles
        except Exception as e:
            return []

    def get_latest_news(self, db: Session, limit: int = 10, hide_fallback: bool = True) -> List[NewsArticle]:
        try:
            real_news_count = db.query(NewsArticle)\
                            .filter(~NewsArticle.url.like('%example.com%'))\
                           .count()
            query = db.query(NewsArticle)
            if hide_fallback and real_news_count > 0:
                query = query.filter(~NewsArticle.url.like('%example.com%'))

            news = query.order_by(
                        NewsArticle.published_at.desc().nullslast(),
                        NewsArticle.id.desc()
                    )\
                    .limit(limit)\
                    .all()
            return news
        except Exception as e:
            return []

    def get_news_stats(self, db: Session) -> Dict:
        try:
            total_news = db.query(NewsArticle).count()

            category_stats = db.query(
                NewsArticle.category,
                func.count(NewsArticle.id)
            ).group_by(NewsArticle.category).all()

            sources_stats = db.query(
                NewsArticle.source,
                func.count(NewsArticle.id)
            ).group_by(NewsArticle.source)\
                .order_by(func.count(NewsArticle.id).desc())\
                .limit(5)\
                .all()

            stats = {
                "total_articles": total_news,
                "categories": dict(category_stats),
                "top_sources": dict(sources_stats),
                "last_updated": datetime.now()
            }

            return stats
        except Exception as e:
            return {
                "total_articles": 0,
                "categories": {},
                "top_sources": {},
                "last_updated": datetime.now()
            }

    def search_news(self, db: Session, query: str) -> List[NewsArticle]:
        try:
            search_term = f"%{query}%"

            results = db.query(NewsArticle)\
                .filter(
                    (NewsArticle.title.ilike(search_term)) |
                    (NewsArticle.content.ilike(search_term))
                )\
                .order_by(NewsArticle.published_at.desc())\
                .all()
            return results
        except Exception as e:
            return []

    def get_available_categories(self, db: Session) -> List[str]:
        try:
            categories = db.query(NewsArticle.category)\
                            .filter(NewsArticle.category.isnot(None))\
                            .distinct()\
                            .all()
            category_list = [cat[0] for cat in categories if cat[0]]
            return category_list
        except Exception as e:
            return []

    def get_news_by_category(self, db: Session, category: str, limit: int = 10) -> List[NewsArticle]:
        try:
            news = db.query(NewsArticle)\
                    .filter(NewsArticle.category == category)\
                    .order_by(NewsArticle.published_at.desc().nullslast())\
                    .limit(limit)\
                    .all()
            return news
        except Exception as e:
            return []

    def get_all_news_paginated(self, db: Session, page: int = 1, per_page: int = 20) -> Dict:
        try:
            total_news = db.query(NewsArticle).count()
            total_pages = (total_news + per_page - 1) // per_page
            offset = (page - 1) * per_page

            news = db.query(NewsArticle)\
                    .order_by(NewsArticle.published_at.desc().nullslast())\
                    .offset(offset)\
                    .limit(per_page)\
                    .all()

            result = {
                "news": news,
                "current_page": page,
                "per_page": per_page,
                "total_news": total_news,
                "total_pages": total_pages,
                "has_prev": page > 1,
                "has_next": page < total_pages
            }
            return result
        except Exception as e:
            return {
                "news": [],
                "current_page": 1,
                "per_page": per_page,
                "total_news": 0,
                "total_pages": 1,
                "has_prev": False,
                "has_next": False
            }

    def get_news_by_id(self, db: Session, article_id: str):
        return db.query(NewsArticle).filter(NewsArticle.id == article_id).first()