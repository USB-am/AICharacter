from sqlalchemy.ext.asyncio import AsyncSession

from app.api.adaptation.models import AdaptationState


class AdaptationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, character_id: int) -> AdaptationState | None:
        return await self.db.get(AdaptationState, character_id)

    async def save(self, state: AdaptationState) -> AdaptationState:
        existing = await self.get(state.character_id)
        if existing:
            existing.params = state.params
            existing.feedback_history = state.feedback_history
        else:
            self.db.add(state)
        await self.db.commit()
        if existing:
            await self.db.refresh(existing)
            return existing
        await self.db.refresh(state)
        return state
