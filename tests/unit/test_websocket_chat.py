from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.chat.models import Conversation
from app.api.chat.repository import ConversationRepository
from app.api.character.models import Character
from app.api.websocket import routes as websocket_routes
from app.main import app


def test_websocket_persists_messages_and_streams_character_reply(monkeypatch):
    conversation = SimpleNamespace(id=1, character_id=7, summary="Earlier conversation", message_count=1)
    character = SimpleNamespace(
        id=7,
        name="Алекс",
        bio="Любознательный собеседник.",
        city="Екатеринбург",
        country="Россия",
        traits={"humor": 0.7},
        friends=[],
        baseline_mood={"valence": 0.2, "arousal": 0.6},
        adaptation_params={"initiative": 0.5},
    )
    saved_messages = [
        SimpleNamespace(role="user", content="Раньше мы говорили о музыке."),
    ]
    captured_prompt = {}

    class FakeSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, traceback):
            return False

        async def get(self, model, item_id):
            if model is Conversation and item_id == conversation.id:
                return conversation
            if model is Character and item_id == character.id:
                return character
            return None

        def add(self, message):
            message.id = len(saved_messages) + 1
            saved_messages.append(message)

        async def commit(self):
            return None

        async def refresh(self, message):
            if not getattr(message, "timestamp", None):
                message.timestamp = datetime.now(timezone.utc)

    monkeypatch.setattr(websocket_routes, "async_session", FakeSession)

    async def recent_messages(self, conversation_id, limit=20):
        return saved_messages[-limit:]

    monkeypatch.setattr(ConversationRepository, "recent_messages", recent_messages)

    async def fake_stream(system_prompt, user_message, settings):
        captured_prompt["system"] = system_prompt
        captured_prompt["user"] = user_message
        yield "Привет"
        yield ", я Алекс."

    monkeypatch.setattr(websocket_routes, "stream_completion", fake_stream)

    with TestClient(app).websocket_connect("/api/v1/ws/chat/1") as websocket:
        websocket.send_json({
            "type": "user_message",
            "payload": {"content": "<b>Привет!</b>"},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        events = [websocket.receive_json() for _ in range(5)]

    assert [event["type"] for event in events] == [
        "typing_start",
        "assistant_token",
        "assistant_token",
        "assistant_message_end",
        "typing_end",
    ]
    assert saved_messages[-2].role == "user"
    assert saved_messages[-2].content == "Привет!"
    assert saved_messages[-1].role == "assistant"
    assert saved_messages[-1].content == "Привет, я Алекс."
    assert conversation.message_count == 3
    assert "Алекс" in captured_prompt["system"]
    assert "Раньше мы говорили о музыке." in captured_prompt["system"]
    assert "<b>" not in captured_prompt["user"]
