from fastapi import APIRouter, Request, Depends, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import asyncio

from starlette.responses import JSONResponse

from app.database.database import get_db
from app.services.ai_service import AIService
from app.services.news_service import NewsService

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

news_service = NewsService()
ai_service = AIService()

@router.get("/")
async def home_page(request: Request, db: Session = Depends(get_db)):
    try:
        latest_news = news_service.get_latest_news(db, limit=10, hide_fallback=True)

        if not latest_news:
            new_articles = await news_service.fetch_new_news(db)
            latest_news = news_service.get_latest_news(db, limit=10)

        stats = news_service.get_news_stats(db)
        available_categories = news_service.get_available_categories(db)

        context = {
            "request": request,
            "title": "Home Page",
            "news": latest_news,
            "total_news": len(latest_news),
            "categories": stats["categories"],
            "top_sources": stats["top_sources"],
            "available_categories": available_categories,
            "active_category": None
        }

        return templates.TemplateResponse("index.html", context)
    except Exception as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "title": "Error",
            "news": [],
            "total_news": 0,
            "categories": {},
            "top_sources": {},
            "available_categories": [],
            "active_category": None
        })

@router.get("/stats")
async def stats_page(request: Request, db: Session = Depends(get_db)):
    try:
        stats = news_service.get_news_stats(db)

        context = {
            "request": request,
            "title": "Stats",
            "stats": stats
        }
        return templates.TemplateResponse("stats.html", context)
    except Exception as e:
        return templates.TemplateResponse("stats.html", {
            "request": request,
            "title": "Error",
            "stats": {
                "total_articles": 0,
                "categories": {},
                "top_sources": {},
                "last_updated": "No data"
            }
        })

@router.get("/search")
async def search_page(request: Request):
    return templates.TemplateResponse("search.html", {
        "request": request,
        "title": "Search",
    })

@router.post("/search")
async def search_results(request: Request, query: str = Form(...), db: Session = Depends(get_db)):
    try:
        results = news_service.search_news(db, query)
        context = {
            "request": request,
            "title": f"Search Results for {query}",
            "news": results,
            "search_query": query,
            "total_news": len(results),
        }
        return templates.TemplateResponse("search_results.html", context)
    except Exception as e:
        return templates.TemplateResponse("search_results.html", {
            "request": request,
            "title": "Error",
            "news": [],
            "search_query": query,
            "total_news": 0,
            "error": str(e)
        })

@router.get("/refresh")
async def refresh_news(request: Request, db: Session = Depends(get_db)):
    try:
        news_articles = await news_service.fetch_new_news(db)
        if news_articles:
            return RedirectResponse(url="/?message=new_news_added", status_code=303)
        else:
            return RedirectResponse(url="/?message=no_new_news", status_code=303)
    except Exception as e:
        return RedirectResponse(url="/?message=refresh_error", status_code=303)

@router.get("/category/{category_name}")
async def news_by_category(request: Request, category_name: str, db: Session = Depends(get_db)):
    try:
        filtered_news = news_service.get_news_by_category(db, category_name, limit=15)

        stats = news_service.get_news_stats(db)
        available_categories = news_service.get_available_categories(db)

        context = {
            "request": request,
            "title": f"News by Category {category_name}",
            "news": filtered_news,
            "total_news": len(filtered_news),
            "categories": stats["categories"],
            "top_sources": stats["top_sources"],
            "available_categories": available_categories,
            "active_category": category_name
        }
        return templates.TemplateResponse("index.html", context)
    except Exception as e:
        return await home_page(request, db)

@router.get("/all-news")
async def all_news_page(request: Request, db: Session = Depends(get_db), page: int = 1, per_page: int = 10):
    try:
        pagination_data = news_service.get_all_news_paginated(db, page=page, per_page=per_page)

        stats = news_service.get_news_stats(db)
        available_categories = news_service.get_available_categories(db)

        context = {
            "request": request,
            "title": f"All News - Page {page}",
            "news": pagination_data["news"],
            "total_news": pagination_data["total_news"],
            "categories": stats["categories"],
            "top_sources": stats["top_sources"],
            "available_categories": available_categories,
            "active_category": None,
            "pagination": {
                "current_page": pagination_data["current_page"],
                "total_pages": pagination_data["total_pages"],
                "has_prev": pagination_data["has_prev"],
                "has_next": pagination_data["has_next"],
                "prev_page": pagination_data["current_page"] - 1 if pagination_data["has_prev"] else None,
                "next_page": pagination_data["current_page"] + 1 if pagination_data["has_next"] else None,
            }
        }
        return templates.TemplateResponse("all_news.html", context)
    except Exception as e:
        return await home_page(request, db)


@router.get("/analyze-sentiment/{article_id}")
async def analyze_sentiment_endpoint(article_id: str, db: Session = Depends(get_db)):
    try:
        article = news_service.get_news_by_id(db, article_id)
        if not article:
            return "Статията не е намерена"

        sentiment = await ai_service.analyze_sentiment(article.content)

        return JSONResponse({
            "sentiment": sentiment,
            "article_id": article_id
        })
    except Exception as e:
        return "Error"


@router.get("/news/fetch-latest")
async def compat_fetch_latest(request: Request, db: Session = Depends(get_db)):
    """Съвместим route за стари линкове"""
    print("🔄 Стар линк /news/fetch-latest - пренасочвам към /refresh")
    return await refresh_news(request, db)

@router.get("/news")
async def compat_news(request: Request, db: Session = Depends(get_db)):
    """Съвместим route за /news"""
    print("📰 Стар линк /news - пренасочвам към начална страница")
    return await home_page(request, db)

@router.get("/news/search")
async def compat_search(request: Request):
    """Съвместим route за /news/search"""
    print("🔍 Стар линк /news/search - пренасочвам към /search")
    return await search_page(request)

@router.get("/about")
async def about_page(request: Request):
    """Временно about page"""
    return templates.TemplateResponse("about.html", {
        "request": request,
        "title": "За нас"
    })
