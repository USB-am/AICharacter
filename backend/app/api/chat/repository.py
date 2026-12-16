from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.chat.models import Conversation, Message


class ConversationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, conversation: Conversation) -> Conversation:
        self.db.add(conversation)
        await self.db.commit()
        await self.db.refresh(conversation)
        return conversation

    async def get(self, conversation_id: int) -> Conversation | None:
        return await self.db.get(Conversation, conversation_id)

    async def list(self) -> list[Conversation]:
        result = await self.db.scalars(select(Conversation).order_by(Conversation.started_at.desc()))
        return list(result)

    async def add_message(self, conversation: Conversation, message: Message) -> Message:
        message.conversation_id = conversation.id
        conversation.message_count += 1
        self.db.add(message)
        await self.db.commit()
        await self.db.refresh(message)
        return message

    async def recent_messages(self, conversation_id: int, limit: int = 20) -> list[Message]:
        result = await self.db.scalars(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.timestamp.desc(), Message.id.desc())
            .limit(limit)
        )
        return list(reversed(result.all()))
