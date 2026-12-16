from app.api.news.repository import NewsRepository


class NewsService:
    def __init__(self, repository: NewsRepository):
        self.repository = repository

    async def list_news(self, city: str | None = None, limit: int = 50):
        return await self.repository.list(city, limit)
