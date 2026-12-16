from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.memory.models import MemoryEntry


class MemoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add(self, entry: MemoryEntry) -> MemoryEntry:
        self.db.add(entry)
        await self.db.commit()
        await self.db.refresh(entry)
        return entry

    async def list(self, character_id: int, user_id: str | None = None) -> list[MemoryEntry]:
        query = select(MemoryEntry).where(MemoryEntry.character_id == character_id)
        if user_id:
            query = query.where(MemoryEntry.user_id == user_id)
        result = await self.db.scalars(query.order_by(MemoryEntry.created_at.desc()).limit(100))
        return list(result)
