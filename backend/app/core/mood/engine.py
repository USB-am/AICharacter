from datetime import datetime, timedelta, timezone
from math import exp

from app.api.mood.models import MoodState


class MoodEngine:
    def clamp(self, value: float, low: float, high: float) -> float:
        return max(low, min(high, value))

    async def get_initial_state(self, character_id: int, baseline: dict, repository):
        state = MoodState(
            character_id=character_id,
            valence=self.clamp(float(baseline.get("valence", 0)), -2, 2),
            arousal=self.clamp(float(baseline.get("arousal", 0.6)), 0, 2),
            triggers=[],
        )
        return await repository.upsert_state(state)

    def decay(self, current: float, baseline: float, elapsed_hours: float, halflife_hours: float = 4.0) -> float:
        factor = exp(-elapsed_hours * 0.6931471805599453 / halflife_hours)
        return baseline + (current - baseline) * factor

    def passive_delta(self, last_activity: datetime, now: datetime | None = None) -> timedelta:
        now = now or datetime.now(timezone.utc)
        if last_activity.tzinfo is None:
            last_activity = last_activity.replace(tzinfo=timezone.utc)
        return now - last_activity
