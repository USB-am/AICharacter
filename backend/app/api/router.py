from fastapi import APIRouter

from app.api.chat.routes import router as chat_router
from app.api.character.routes import router as character_router
from app.api.mood.routes import router as mood_router
from app.api.memory.routes import router as memory_router
from app.api.news.routes import router as news_router
from app.api.adaptation.routes import router as adaptation_router
from app.api.websocket.routes import router as websocket_router


api_router = APIRouter(prefix="/api/v1")

api_router.include_router(chat_router)
api_router.include_router(character_router)
api_router.include_router(mood_router)
api_router.include_router(memory_router)
api_router.include_router(news_router)
api_router.include_router(adaptation_router)
api_router.include_router(websocket_router)
