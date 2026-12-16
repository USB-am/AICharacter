from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.memory.repository import MemoryRepository
from app.api.memory.schemas import MemoryCreate, MemoryRead
from app.api.memory.service import MemoryService
from app.database import get_db

router = APIRouter(prefix="/memory", tags=["memory"])


def get_service(db: AsyncSession = Depends(get_db)) -> MemoryService:
    return MemoryService(MemoryRepository(db))


@router.post("", response_model=MemoryRead, status_code=201)
async def create_memory(payload: MemoryCreate, service: MemoryService = Depends(get_service)):
    return await service.create(payload)


@router.get("/{character_id}", response_model=list[MemoryRead])
async def list_memories(character_id: int, user_id: str | None = None, service: MemoryService = Depends(get_service)):
    return await service.list(character_id, user_id)
