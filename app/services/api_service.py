from http.client import responses
import httpx
import asyncio
from typing import List, Dict
from datetime import datetime, timedelta

class APIService:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={"User-Agent": "NewsAnalyzer/1.0"}
        )
        self.api_key = "d6b6f092b81f4c25a7df873ef94dfa00"
        self.base_url = "https://newsapi.org/v2"
        self._setup_fallback_news()

    def _setup_fallback_news(self):
        self.fallback_news = [
            {
                "title": "Иновации в изкуствения интелект променят технологиите",
                "content": "Съвременните разработки в AI доведоха до пробив в автоматизацията и машинното обучение. Компаниите по целия свет внедряват AI решения за оптимизация на бизнес процеси и подобряване на потребителския опит.",
                "source": "Tech News BG",
                "url": "https://example.com/ai-innovations",
                "published_at": datetime.now() - timedelta(hours=2)
            },
            {
                "title": "Български стартъп привлича международни инвестиции",
                "content": "Млада българска технологична компания успя да привлече значително финансиране от международни инвеститори. Стартъпът разработва иновативни софтуерни решения в областта на киберсигурността и облачните технологии.",
                "source": "Business Daily",
                "url": "https://example.com/startup-funding",
                "published_at": datetime.now() - timedelta(hours=5)
            },
            {
                "title": "Спортен успех за български атлет на международно състезание",
                "content": "Български спортист постига значителен успех на международно състезание, спечелвайки златен медал в своята дисциплина. Този успех поставя началото на нова серия от постижения за българския спорт.",
                "source": "Sport Bulgaria",
                "url": "https://example.com/sports-victory",
                "published_at": datetime.now() - timedelta(hours=3)
            }
        ]

    async def fetch_news(self, use_fallback: bool = True) -> List[Dict]:
        headlines = await self._fetch_top_headlines("us", "general", 5)
        if headlines:
            return headlines

        search_results = await self._fetch_by_keywords(["technology", "sports", "politics"])
        if search_results:
            return search_results

        if use_fallback:
            return self.fallback_news

        return []

    async def _fetch_top_headlines(self, country: str, category: str, page_size: int) -> List[Dict]:
        try:
            params = {
                "country": country,
                "pageSize": page_size,
                "apiKey": self.api_key,
            }

            if category:
                params["category"] = category

            response = await self.client.get(f"{self.base_url}/top-headlines", params=params)

            if response.status_code == 200:
                data = response.json()
                articles = self._process_newsapi_response(data)

                if articles:
                    return articles
                else:
                    return []
            else:
                error_msg = f"NewsAPI грешка: {response.status_code}"
                print(f"{error_msg}")
                if response.text:
                    print(f"Детайли: {response.text[:100]}...")
                return []

        except httpx.RequestError as e:
            print(f"Мрежова грешка: {e}")
            return []
        except Exception as e:
            print(f"Неочаквана грешка: {e}")
            return []

    async def _fetch_by_keywords(self, keywords_list: List[str]) -> List[Dict]:
        for keyword in keywords_list:
            try:
                params = {
                    "q": keyword,
                    "language": "en",
                    "pageSize": 5,
                    "apiKey": self.api_key,
                    "sortBy": "publishedAt"
                }
                response = await self.client.get(f"{self.base_url}/everything", params=params)

                if response.status_code == 200:
                    data = response.json()
                    articles = self._process_newsapi_response(data)

                    if articles:
                        return articles
                    else:
                        print(f"Няма новини за '{keyword}'")
                else:
                    print(f"Грешка при търсене на '{keyword}': {response.status_code}")
            except Exception as e:
                print(f"Грешка при търсене на '{keyword}': {e}")

            return []

    def _process_newsapi_response(self, data: Dict) -> List[Dict]:
        articles = []

        if not data or not isinstance(data, dict):
            return articles

        if data.get("status") != "ok":
            return articles

        news_articles = data.get("articles", [])

        for article_data in news_articles:
            try:
                if not article_data or not isinstance(article_data, dict):
                    continue

                title = article_data.get("title")
                if not title or title == "[Removed]":
                    continue

                processed_article = {
                    "title": title.strip(),
                    "content": article_data.get("description") or article_data.get("content") or "Няма описание",
                    "source": article_data.get("source", {}).get("name", "Unknown Source"),
                    "url": article_data.get("url", ""),
                    "published_at": self._parse_date(article_data.get("publishedAt")),
                    "author": article_data.get("author", "Unknown Author")
                }

                if "[+" in processed_article["content"]:
                    processed_article["content"] = processed_article["content"].split("[+")[0]

                articles.append(processed_article)
            except Exception as e:
                continue
        return articles

    def _parse_date(self, date_string: str) -> datetime:
        if not date_string:
            return datetime.now()

        try:
            if date_string.endswith("Z"):
                date_string = date_string[:-1] + "+00:00"
            return datetime.fromisoformat(date_string)
        except Exception as e:
            return datetime.now()

    async def close(self):
        await self.client.aclose()
