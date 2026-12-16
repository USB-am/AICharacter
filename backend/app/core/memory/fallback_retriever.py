from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.memory.models import MemoryEntry


class FallbackRetriever:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def retrieve(self, character_id: int, query: str, limit: int = 5) -> list[str]:
        normalized = f"%{query.strip()}%"
        result = await self.db.scalars(
            select(MemoryEntry)
            .where(MemoryEntry.character_id == character_id)
            .where(MemoryEntry.content.ilike(normalized))
            .order_by(MemoryEntry.importance.desc(), MemoryEntry.created_at.desc())
            .limit(limit)
        )
        return [entry.content for entry in result]
