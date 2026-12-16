from datetime import datetime

from pydantic import BaseModel


class NewsRead(BaseModel):
    id: int
    city: str
    country: str
    title: str
    summary: str
    url: str
    source: str
    published_at: datetime | None
    fetched_at: datetime
    sentiment: str
    tags: list[str]

    model_config = {"from_attributes": True}
