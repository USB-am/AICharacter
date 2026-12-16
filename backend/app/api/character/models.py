from sqlalchemy import Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Character(Base):
    __tablename__ = "characters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    bio: Mapped[str] = mapped_column(Text, nullable=False, default="")
    city: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    country: Mapped[str] = mapped_column(String(100), nullable=False, default="")
    locale: Mapped[str] = mapped_column(String(20), nullable=False, default="ru-RU")
    traits: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    baseline_mood: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    friends: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    adaptation_params: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    prompt_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
