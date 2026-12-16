from app.api.memory.models import MemoryEntry
from app.api.memory.repository import MemoryRepository
from app.api.memory.schemas import MemoryCreate


class MemoryService:
    def __init__(self, repository: MemoryRepository):
        self.repository = repository

    async def create(self, payload: MemoryCreate):
        entry = MemoryEntry(**payload.model_dump())
        return await self.repository.add(entry)

    async def list(self, character_id: int, user_id: str | None = None):
        return await self.repository.list(character_id, user_id)
