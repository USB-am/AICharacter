from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.character.models import Character


class CharacterRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list(self) -> list[Character]:
        result = await self.db.scalars(select(Character).order_by(Character.id))
        return list(result)

    async def get(self, character_id: int) -> Character | None:
        return await self.db.get(Character, character_id)

    async def create(self, character: Character) -> Character:
        self.db.add(character)
        await self.db.commit()
        await self.db.refresh(character)
        return character
