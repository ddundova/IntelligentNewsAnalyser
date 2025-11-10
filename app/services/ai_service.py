import random
import asyncio
from typing import List
from app.models.news_models import NewsCategory

class AIService:
    def __init__(self):
        self.categories = [cat.value for cat in NewsCategory]
        self.sentiments = ["Позитивен", "Негативен", "Неутрален"]

    async def classify_news(self, title: str, content: str) -> str:
        await asyncio.sleep(1)

        content_lower = content.lower()

        if any(word in content_lower for word in ["политик", "правителств", "министър", "парламент", "избор", "politics", "government", "minister", "parliament", "election", "president"]):
            return "Политика"
        elif any(word in content_lower for word in ["спорт", "мач", "гол", "състезани", "футбол", "баскетбол", "sports", "match", "goal", "game", "football", "basketball", "player"]):
            return "Спорт"
        elif any(word in content_lower for word in ["технолог", "компютър", "софтуер", "интернет", "дигитален", "technology", "computer", "software", "internet", "digital", "smartphone", "ai", "artificial intelligence"]):
            return "Технологии"
        elif any(word in content_lower for word in ["бизнес", "икономик", "пазар", "компани", "финанс", "business", "economy", "market", "company", "finance", "investment", "stock"]):
            return "Бизнес"
        elif any(word in content_lower for word in ["наук", "изследван", "учен", "открит", "експеримент", "science", "research", "scientist", "discovery", "experiment", "study"]):
            return "Наука"
        elif any(word in content_lower for word in ["здрав", "медицин", "болест", "лекар", "болниц", "health", "medical", "disease", "doctor", "hospital", "virus", "vaccine"]):
            return "Здраве"
        elif any(word in content_lower for word in ["автомобил", "кол", "шофьор", "път", "движен", "car", "vehicle", "driver", "road", "motor", "engine"]):
            return "Автомобили"
        elif any(word in content_lower for word in ["еколог", "климат", "природ", "замърсяван", "енерг", "ecology", "climate", "nature", "pollution", "energy", "environment"]):
            return "Околна среда"
        else:
            return random.choice(self.categories)

    async def generate_summary(self, content: str, max_sentences: int = 2) -> str:
        await asyncio.sleep(0.6)

        sentences = [s.strip() for s in content.split('.') if s.strip() and len(s.strip()) > 10]

        if not sentences:
            return "Анализът на съдържанието не успя да генерира резюме."

        if len(sentences) <= max_sentences:
            summary = '. '.join(sentences) + '.'
        else:
            # Първо изречение + произволно от останалите
            selected = [sentences[0]]
            other_indices = list(range(1, min(len(sentences), 5)))  # Ограничаваме избора до първите 5
            if other_indices:
                selected.append(sentences[random.choice(other_indices)])

            summary = '. '.join(selected) + '.'

        # Добавяме AI-подобен префикс за по-реалистичност
        ai_prefixes = [
            "Анализът показва, че ",
            "Според обработените данни, ",
            "Ключовите точки са: ",
            "Резюмето на новината: ",
            "Основната информация: "
        ]

        # Понякога добавяме префикс за по-естествен вид
        if random.random() > 0.7:  # 30% шанс за префикс
            prefix = random.choice(ai_prefixes)
            # Правим първата буква на малка, ако префиксът не завършва с двоеточие
            if not prefix.endswith(': '):
                summary = summary[0].lower() + summary[1:]
            summary = prefix + summary

        return summary

    async def analyze_sentiment(self, content: str) -> str:
        await asyncio.sleep(1.5)

        positive_words = ["добр", "успех", "растеж", "победа", "развити", "положителен",
                          "напредък", "радост", "добре", "добро", "успешен", "прогрес",
                          "оптимиз", "просперитет", "издънка", "триумф", "рекорд", "надежда",
                          "good", "great", "excellent", "amazing", "wonderful", "success",
                          "growth", "victory", "development", "positive", "progress", "joy",
                          "happy", "love", "peace", "harmony", "prosper", "flourish",
                          "healthy", "strong", "beautiful", "awesome", "outstanding", "hope"]

        negative_words = ["лош", "проблем", "криз", "загуб", "конфликт", "негативен",
                          "спад", "трудност", "провал", "катастрофа", "трагедия",
                          "неуспех", "проблем", "затруднен", "риск", "опасност", "грижа",
                          "bad", "problem", "crisis", "loss", "conflict", "negative",
                          "decline", "difficulty", "failure", "disaster", "tragedy",
                          "unsuccessful", "risk", "danger", "worry", "stress", "anxiety",
                          "fear", "pain", "suffering", "destroy", "issue", "trouble",
                          "unhappiness", "sorrow", "sadness", "depression"]

        content_lower = content.lower()

        positive_count = sum(1 for word in positive_words if word in content_lower)
        negative_count = sum(1 for word in negative_words if word in content_lower)

        if positive_count > negative_count:
           return "Позитивен"
        elif negative_count > positive_count:
            return "Негативен"
        elif positive_count == 0 and negative_count == 0:
            return "Обективен"
        else:
            return random.choice(["Неутрален", "Балансиран"])

    async def extract_keywords(self, content: str, max_keywords: int = 5) -> List[str]:
        await asyncio.sleep(0.2)

        common_words = {"и", "в", "на", "с", "за", "от", "се", "да", "не", "по"}
        words = content.lower().split()

        keywords = [word for word in words if word not in common_words and len(word) > 4]

        from collections import Counter
        word_counts = Counter(keywords)
        return [word for word, count in word_counts.most_common(max_keywords)]
