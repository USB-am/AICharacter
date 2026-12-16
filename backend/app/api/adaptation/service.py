from datetime import datetime, timezone

from app.api.adaptation.models import AdaptationState
from app.api.adaptation.repository import AdaptationRepository
from app.api.adaptation.schemas import FeedbackCreate
from app.core.adaptation.engine import AdaptationEngine


class AdaptationService:
    def __init__(self, repository: AdaptationRepository):
        self.repository = repository
        self.engine = AdaptationEngine()

    async def get_state(self, character_id: int):
        state = await self.repository.get(character_id)
        if state:
            return state
        state = AdaptationState(character_id=character_id, params=self.engine.default_params(), feedback_history=[])
        return await self.repository.save(state)

    async def apply_feedback(self, character_id: int, payload: FeedbackCreate):
        state = await self.get_state(character_id)
        params = self.engine.apply_feedback(state.params, payload.kind, payload.value)
        history = list(state.feedback_history)
        history.append({"kind": payload.kind, "value": payload.value, "timestamp": datetime.now(timezone.utc).isoformat()})
        return await self.repository.save(
            AdaptationState(character_id=character_id, params=params, feedback_history=history[-100:])
        )

    async def reset(self, character_id: int):
        return await self.repository.save(
            AdaptationState(character_id=character_id, params=self.engine.default_params(), feedback_history=[])
        )
