from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.character.models import Character
from app.api.mood.repository import MoodRepository
from app.api.mood.schemas import MoodEventCreate, MoodRead
from app.api.mood.service import MoodService
from app.database import get_db

router = APIRouter(prefix="/mood", tags=["mood"])


def get_service(db: AsyncSession = Depends(get_db)) -> MoodService:
    return MoodService(MoodRepository(db))


@router.get("/{character_id}", response_model=MoodRead)
async def get_mood(character_id: int, db: AsyncSession = Depends(get_db), service: MoodService = Depends(get_service)):
    character = await db.get(Character, character_id)
    baseline = character.baseline_mood if character else None
    return await service.get_state(character_id, baseline)


@router.post("/events", response_model=dict)
async def add_mood_event(payload: MoodEventCreate, service: MoodService = Depends(get_service)):
    event = await service.add_event(payload)
    return {"id": event.id, "source": event.source}
