from datetime import datetime

from pydantic import BaseModel, Field


class MoodRead(BaseModel):
    character_id: int
    valence: float = Field(ge=-2, le=2)
    arousal: float = Field(ge=0, le=2)
    triggers: list[str] = Field(default_factory=list)
    updated_at: datetime

    model_config = {"from_attributes": True}


class MoodEventCreate(BaseModel):
    character_id: int
    source: str = Field(max_length=50)
    delta_valence: float = Field(ge=-2, le=2)
    delta_arousal: float = Field(ge=-2, le=2)
    description: str = ""
