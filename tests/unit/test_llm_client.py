import asyncio
from types import SimpleNamespace

from app.core.llm.client import stream_completion


def test_stream_completion_uses_configured_provider_base_url(monkeypatch):
    captured = {}

    class FakeStream:
        def __aiter__(self):
            async def tokens():
                yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="ответ"))])
            return tokens()

    class FakeCompletions:
        async def create(self, **kwargs):
            captured["request"] = kwargs
            return FakeStream()

    class FakeOpenAI:
        def __init__(self, **kwargs):
            captured["client"] = kwargs
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr("openai.AsyncOpenAI", FakeOpenAI)
    settings = SimpleNamespace(
        openai_api_key="not-a-real-key",
        openai_base_url="https://openrouter.ai/api/v1",
        openai_timeout_seconds=10,
        openai_model="liquid/lfm-3-1.7b:free",
        openai_temperature=0.8,
        openai_max_tokens=100,
    )

    async def collect():
        return [token async for token in stream_completion("system", "hello", settings)]

    assert asyncio.run(collect()) == ["ответ"]
    assert captured["client"]["base_url"] == "https://openrouter.ai/api/v1"
