from datetime import datetime

from pydantic import BaseModel, Field


class MemoryCreate(BaseModel):
    character_id: int
    user_id: str | None = None
    type: str = Field(pattern="^(fact|event|story|friend_update)$")
    content: str = Field(min_length=1, max_length=10000)
    importance: float = Field(default=0.5, ge=0, le=1)
    expires_at: datetime | None = None


class MemoryRead(MemoryCreate):
    id: int
    embedding_id: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
