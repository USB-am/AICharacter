from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError
import structlog

from app.api.character.models import Character
from app.api.chat.models import Conversation
from app.api.chat.repository import ConversationRepository
from app.api.chat.service import ChatService
from app.api.websocket.handlers import utc_now
from app.api.websocket.manager import ConnectionManager
from app.config import get_settings
from app.core.llm.prompts import build_system_prompt
from app.core.llm.client import stream_completion
from app.database import async_session

router = APIRouter(prefix="/ws", tags=["websocket"])
manager = ConnectionManager()
logger = structlog.get_logger(__name__)


async def send_error(websocket: WebSocket, code: str, message: str, fallback: bool = False):
    await websocket.send_json({
        "type": "error",
        "payload": {"code": code, "message": message, "fallback": fallback},
        "timestamp": utc_now(),
    })


@router.websocket("/chat/{session_id}")
async def chat_socket(websocket: WebSocket, session_id: str):
    try:
        conversation_id = int(session_id)
    except ValueError:
        await websocket.close(code=1008, reason="Invalid conversation id")
        return

    await manager.connect(session_id, websocket)
    try:
        async with async_session() as db:
            conversation = await db.get(Conversation, conversation_id)
            character = await db.get(Character, conversation.character_id) if conversation else None
        if not conversation or not character:
            await send_error(websocket, "CONVERSATION_NOT_FOUND", "Чат или персонаж не найден.")
            await websocket.close(code=1008)
            return

        while True:
            data = await websocket.receive_json()
            if not isinstance(data, dict):
                await send_error(websocket, "INVALID_EVENT", "Сообщение WebSocket должно быть JSON-объектом.")
                continue
            message_type = data.get("type")
            if message_type == "ping":
                await websocket.send_json({"type": "pong", "payload": {}, "timestamp": utc_now()})
            elif message_type == "user_message":
                payload = data.get("payload")
                raw_content = payload.get("content", "") if isinstance(payload, dict) else ""
                if not isinstance(raw_content, str):
                    await send_error(websocket, "INVALID_MESSAGE", "Текст сообщения должен быть строкой.")
                    continue

                await websocket.send_json({"type": "typing_start", "payload": {}, "timestamp": utc_now()})
                try:
                    async with async_session() as db:
                        service = ChatService(ConversationRepository(db))
                        context = await service.prepare_turn(conversation_id, raw_content)
                except ValidationError:
                    await send_error(websocket, "INVALID_MESSAGE", "Сообщение пустое или превышает 20000 символов.")
                    await websocket.send_json({"type": "typing_end", "payload": {}, "timestamp": utc_now()})
                    continue

                if not context:
                    await send_error(websocket, "CONVERSATION_NOT_FOUND", "Чат или персонаж не найден.")
                    await websocket.send_json({"type": "typing_end", "payload": {}, "timestamp": utc_now()})
                    continue

                character, summary, history, sanitized_content = context
                history_lines = []
                if summary:
                    history_lines.append(f"Предыдущее резюме диалога: {summary}")
                history_lines.extend(f"{item.role}: {item.content}" for item in history)
                mood = character.baseline_mood or {"valence": 0.0, "arousal": 0.6}
                system_prompt = build_system_prompt(
                    character,
                    mood,
                    [],
                    [],
                    history_lines,
                    None,
                    character.adaptation_params,
                )

                accumulated = ""
                async for token in stream_completion(system_prompt, sanitized_content, get_settings()):
                    accumulated += token
                    await websocket.send_json({
                        "type": "assistant_token",
                        "payload": {"token": token, "accumulated": accumulated},
                        "timestamp": utc_now(),
                    })

                if not accumulated:
                    await send_error(websocket, "EMPTY_MODEL_RESPONSE", "Модель вернула пустой ответ.", fallback=True)
                    await websocket.send_json({"type": "typing_end", "payload": {}, "timestamp": utc_now()})
                    continue

                async with async_session() as db:
                    service = ChatService(ConversationRepository(db))
                    await service.save_assistant_message(conversation_id, accumulated)

                await websocket.send_json({
                    "type": "assistant_message_end",
                    "payload": {
                        "full_content": accumulated,
                        "mood": mood,
                        "sources": [],
                    },
                    "timestamp": utc_now(),
                })
                await websocket.send_json({"type": "typing_end", "payload": {}, "timestamp": utc_now()})
            elif message_type == "feedback":
                await websocket.send_json({
                    "type": "mood_update",
                    "payload": {"valence": 0.0, "arousal": 0.6, "triggers": ["feedback"]},
                    "timestamp": utc_now(),
                })
            else:
                await send_error(websocket, "UNKNOWN_MESSAGE_TYPE", "Unsupported message type")
    except WebSocketDisconnect:
        pass
    except SQLAlchemyError:
        logger.exception("websocket_database_error", conversation_id=conversation_id)
        try:
            await send_error(websocket, "DATABASE_ERROR", "Не удалось сохранить сообщение.", fallback=False)
        except WebSocketDisconnect:
            pass
    finally:
        manager.disconnect(session_id, websocket)
