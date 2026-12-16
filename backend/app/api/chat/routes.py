from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.chat.repository import ConversationRepository
from app.api.chat.schemas import ConversationCreate, ConversationRead, MessageCreate, MessageRead
from app.api.chat.service import ChatService
from app.database import get_db

router = APIRouter(prefix="/chat", tags=["chat"])


def get_service(db: AsyncSession = Depends(get_db)) -> ChatService:
    return ChatService(ConversationRepository(db))


@router.post("/conversations", response_model=ConversationRead, status_code=status.HTTP_201_CREATED)
async def create_conversation(payload: ConversationCreate, service: ChatService = Depends(get_service)):
    return await service.create_conversation(payload)


@router.get("/conversations", response_model=list[ConversationRead])
async def list_conversations(service: ChatService = Depends(get_service)):
    return await service.list_conversations()


@router.get("/conversations/{conversation_id}", response_model=ConversationRead)
async def get_conversation(conversation_id: int, service: ChatService = Depends(get_service)):
    conversation = await service.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageRead])
async def list_messages(conversation_id: int, service: ChatService = Depends(get_service)):
    messages = await service.list_messages(conversation_id)
    if messages is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return messages


@router.post("/conversations/{conversation_id}/messages", response_model=MessageRead)
async def add_message(
    conversation_id: int,
    payload: MessageCreate,
    service: ChatService = Depends(get_service),
):
    message = await service.add_message(conversation_id, payload)
    if not message:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return message
