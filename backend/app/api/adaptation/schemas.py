from datetime import datetime

from pydantic import BaseModel, Field


class AdaptationRead(BaseModel):
    character_id: int
    params: dict
    feedback_history: list[dict]
    updated_at: datetime

    model_config = {"from_attributes": True}


class FeedbackCreate(BaseModel):
    kind: str = Field(pattern="^(style|tone|length)$")
    value: float = Field(ge=-1, le=1)
