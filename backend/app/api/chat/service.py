from app.api.character.models import Character
from app.api.chat.models import Conversation, Message
from app.api.chat.repository import ConversationRepository
from app.api.chat.schemas import ConversationCreate, MessageCreate
from app.core.security.sanitize import sanitize_html


class ChatService:
    def __init__(self, repository: ConversationRepository):
        self.repository = repository

    async def create_conversation(self, payload: ConversationCreate):
        return await self.repository.create(Conversation(**payload.model_dump()))

    async def get_conversation(self, conversation_id: int):
        return await self.repository.get(conversation_id)

    async def list_conversations(self):
        return await self.repository.list()

    async def list_messages(self, conversation_id: int, limit: int = 100):
        if not await self.repository.get(conversation_id):
            return None
        return await self.repository.recent_messages(conversation_id, limit)

    async def add_message(self, conversation_id: int, payload: MessageCreate):
        conversation = await self.repository.get(conversation_id)
        if not conversation:
            return None
        sanitized = payload.model_copy(update={"content": sanitize_html(payload.content)})
        return await self.repository.add_message(conversation, Message(**sanitized.model_dump()))

    async def prepare_turn(self, conversation_id: int, content: str):
        sanitized_content = sanitize_html(content).strip()
        payload = MessageCreate(role="user", content=sanitized_content)
        conversation = await self.repository.get(conversation_id)
        if not conversation:
            return None

        character = await self.repository.db.get(Character, conversation.character_id)
        if not character:
            return None

        history = await self.repository.recent_messages(conversation_id)
        await self.repository.add_message(
            conversation,
            Message(role=payload.role, content=payload.content),
        )
        return character, conversation.summary, history, payload.content

    async def save_assistant_message(self, conversation_id: int, content: str):
        conversation = await self.repository.get(conversation_id)
        if not conversation:
            return None
        message = Message(role="assistant", content=content)
        return await self.repository.add_message(conversation, message)
