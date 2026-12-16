from pydantic import BaseModel, Field


class CharacterRead(BaseModel):
    id: int
    name: str
    bio: str
    city: str
    country: str
    locale: str
    traits: dict
    baseline_mood: dict
    friends: list[dict]
    adaptation_params: dict
    prompt_version: int

    model_config = {"from_attributes": True}


class CharacterCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    bio: str = ""
    city: str = ""
    country: str = ""
    locale: str = "ru-RU"
    traits: dict = Field(default_factory=dict)
    baseline_mood: dict = Field(default_factory=lambda: {"valence": 0.0, "arousal": 0.6})
    friends: list[dict] = Field(default_factory=list)
    adaptation_params: dict = Field(default_factory=dict)
