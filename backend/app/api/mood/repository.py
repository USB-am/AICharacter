from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.mood.models import MoodEvent, MoodState


class MoodRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_state(self, character_id: int) -> MoodState | None:
        return await self.db.get(MoodState, character_id)

    async def upsert_state(self, state: MoodState) -> MoodState:
        existing = await self.get_state(state.character_id)
        if existing:
            existing.valence = state.valence
            existing.arousal = state.arousal
            existing.triggers = state.triggers
        else:
            self.db.add(state)
        await self.db.commit()
        if existing:
            await self.db.refresh(existing)
            return existing
        await self.db.refresh(state)
        return state

    async def add_event(self, event: MoodEvent) -> MoodEvent:
        self.db.add(event)
        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def recent_events(self, character_id: int, hours: int = 6) -> list[MoodEvent]:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        result = await self.db.scalars(
            select(MoodEvent)
            .where(MoodEvent.character_id == character_id, MoodEvent.created_at >= cutoff)
            .order_by(MoodEvent.created_at.desc())
        )
        return list(result)
