from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.adaptation.repository import AdaptationRepository
from app.api.adaptation.schemas import AdaptationRead, FeedbackCreate
from app.api.adaptation.service import AdaptationService
from app.database import get_db

router = APIRouter(prefix="/adaptation", tags=["adaptation"])


def get_service(db: AsyncSession = Depends(get_db)) -> AdaptationService:
    return AdaptationService(AdaptationRepository(db))


@router.get("/{character_id}", response_model=AdaptationRead)
async def get_adaptation(character_id: int, service: AdaptationService = Depends(get_service)):
    return await service.get_state(character_id)


@router.post("/{character_id}/feedback", response_model=AdaptationRead)
async def apply_feedback(character_id: int, payload: FeedbackCreate, service: AdaptationService = Depends(get_service)):
    return await service.apply_feedback(character_id, payload)


@router.post("/{character_id}/reset", response_model=AdaptationRead)
async def reset_adaptation(character_id: int, service: AdaptationService = Depends(get_service)):
    return await service.reset(character_id)
