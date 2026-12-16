from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.news.repository import NewsRepository
from app.api.news.schemas import NewsRead
from app.api.news.service import NewsService
from app.database import get_db

router = APIRouter(prefix="/news", tags=["news"])


def get_service(db: AsyncSession = Depends(get_db)) -> NewsService:
    return NewsService(NewsRepository(db))


@router.get("", response_model=list[NewsRead])
async def list_news(city: str | None = None, limit: int = 50, service: NewsService = Depends(get_service)):
    return await service.list_news(city, min(max(limit, 1), 200))
