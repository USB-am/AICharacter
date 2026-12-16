from app.api.character.models import Character
from app.api.character.repository import CharacterRepository
from app.api.character.schemas import CharacterCreate


class CharacterService:
    def __init__(self, repository: CharacterRepository):
        self.repository = repository

    async def list_characters(self):
        return await self.repository.list()

    async def get_character(self, character_id: int):
        return await self.repository.get(character_id)

    async def create_character(self, payload: CharacterCreate):
        character = Character(**payload.model_dump())
        return await self.repository.create(character)
