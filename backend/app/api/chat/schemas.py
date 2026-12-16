from datetime import datetime

from pydantic import BaseModel, Field


class ConversationRead(BaseModel):
    id: int
    character_id: int
    user_id: str | None
    started_at: datetime
    summary: str | None
    message_count: int
    last_summarized_at: datetime | None

    model_config = {"from_attributes": True}


class ConversationCreate(BaseModel):
    character_id: int
    user_id: str | None = None


class MessageRead(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    timestamp: datetime
    mood_snapshot: dict | None = None
    tokens_used: int | None = None

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    role: str = Field(pattern="^(user|assistant|system)$")
    content: str = Field(min_length=1, max_length=20000)
