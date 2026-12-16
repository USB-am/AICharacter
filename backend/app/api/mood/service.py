from app.api.mood.models import MoodEvent
from app.api.mood.repository import MoodRepository
from app.api.mood.schemas import MoodEventCreate
from app.core.mood.engine import MoodEngine


class MoodService:
    def __init__(self, repository: MoodRepository):
        self.repository = repository
        self.engine = MoodEngine()

    async def get_state(self, character_id: int, baseline: dict | None = None):
        state = await self.repository.get_state(character_id)
        if state:
            return state
        baseline = baseline or {"valence": 0.0, "arousal": 0.6}
        return await self.engine.get_initial_state(character_id, baseline, self.repository)

    async def add_event(self, payload: MoodEventCreate):
        event = MoodEvent(**payload.model_dump())
        return await self.repository.add_event(event)
