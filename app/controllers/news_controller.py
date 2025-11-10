from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List

from app.database.database import get_db
from app.services.news_service import NewsService
from app.models.news_models import NewsArticle

router = APIRouter(prefix="/news", tags=["news"])
templates = Jinja2Templates(directory="app/templates")
news_service = NewsService()

@router.get("/")
async def index(request: Request, db: Session = Depends(get_db)):
    try:
        all_news = news_service.get_all_news(db)
        if not all_news:
            all_news = await news_service.fetch_latest_news(db, country="us")
        return templates.TemplateResponse("news.html", {
            "request": request,
            "news": all_news,
            "total_news": len(all_news)
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Грешка при зареждане на новини: {e}")

@router.get("/fetch-latest")
async def fetch_latest_news(request: Request, db: Session = Depends(get_db)):
    try:
        articles = await news_service.fetch_latest_news(db, country="us")
        return {
            "status": "success",
            "message": f"Добавени {len(articles)} нови новини",
            "articles": len(articles)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Грешка при събиране на новини: {e}")


@router.post("/search")
async def search_news(request: Request, query: str = Form(...), db: Session = Depends(get_db)):
    try:
        articles = await news_service.search_and_analyze_news(db, query)
        return templates.TemplateResponse("news.html", {
            "request": request,
            "news": articles,
            "search_query": query,
            "total_news": len(articles)
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Грешка при търсене: {e}")

@router.get("/api/all")
async def get_all_news_api(db: Session = Depends(get_db)):
    try:
        news = news_service.get_all_news(db)
        return {
            "status": "success",
            "total": len(news),
            "articles": [
                {
                    "id": article.id,
                    "title": article.title,
                    "category": article.category,
                    "source": article.source,
                    "summary": article.summary,
                    "published_at": article.published_at.isoformat() if article.published_at else None
                }
                for article in news
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Грешка: {e}")