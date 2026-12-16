from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.news.models import NewsCache


class NewsRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list(self, city: str | None = None, limit: int = 50) -> list[NewsCache]:
        query = select(NewsCache)
        if city:
            query = query.where(NewsCache.city == city)
        result = await self.db.scalars(query.order_by(NewsCache.published_at.desc().nullslast()).limit(limit))
        return list(result)

    async def add(self, item: NewsCache) -> NewsCache:
        self.db.add(item)
        await self.db.commit()
        await self.db.refresh(item)
        return item
