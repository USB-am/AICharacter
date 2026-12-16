from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.character.repository import CharacterRepository
from app.api.character.schemas import CharacterCreate, CharacterRead
from app.api.character.service import CharacterService
from app.database import get_db

router = APIRouter(prefix="/character", tags=["character"])


def get_service(db: AsyncSession = Depends(get_db)) -> CharacterService:
    return CharacterService(CharacterRepository(db))


@router.get("", response_model=list[CharacterRead])
async def list_characters(service: CharacterService = Depends(get_service)):
    return await service.list_characters()


@router.get("/{character_id}", response_model=CharacterRead)
async def get_character(character_id: int, service: CharacterService = Depends(get_service)):
    character = await service.get_character(character_id)
    if not character:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Character not found")
    return character


@router.post("", response_model=CharacterRead, status_code=status.HTTP_201_CREATED)
async def create_character(payload: CharacterCreate, service: CharacterService = Depends(get_service)):
    return await service.create_character(payload)
