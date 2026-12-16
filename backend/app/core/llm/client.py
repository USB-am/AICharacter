import hashlib
import time

import structlog
import tiktoken

logger = structlog.get_logger(__name__)


class TokenCounter:
    def count(self, text: str, model: str = "gpt-4o-mini") -> int:
        try:
            encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text))


class CostTracker:
    def __init__(self, prompt_cost_per_1k: float = 0.00015, completion_cost_per_1k: float = 0.0006):
        self.prompt_cost_per_1k = prompt_cost_per_1k
        self.completion_cost_per_1k = completion_cost_per_1k

    def calculate(self, prompt_tokens: int, completion_tokens: int) -> float:
        return (
            prompt_tokens / 1000 * self.prompt_cost_per_1k
            + completion_tokens / 1000 * self.completion_cost_per_1k
        )


def prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt[:500].encode("utf-8")).hexdigest()


def latency_ms(started_at: float) -> int:
    return int((time.perf_counter() - started_at) * 1000)


async def stream_completion(system_prompt: str, user_message: str, settings=None):
    if settings is None:
        from app.config import get_settings
        settings = get_settings()
    if not settings.openai_api_key:
        yield "Ключ OpenAI не настроен. Сообщение сохранено локально."
        return

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            timeout=settings.openai_timeout_seconds,
        )
        stream = await client.chat.completions.create(
            model=settings.openai_model,
            temperature=settings.openai_temperature,
            max_tokens=settings.openai_max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "<<<USER_MESSAGE>>>\n" + user_message + "\n<<<END_USER_MESSAGE>>>"},
            ],
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    except Exception as exc:
        logger.exception(
            "llm_stream_failed",
            error_type=type(exc).__name__,
            status_code=getattr(exc, "status_code", None),
            error_code=getattr(exc, "code", None),
            model=settings.openai_model,
            base_url=settings.openai_base_url,
        )
        yield "Не удалось получить ответ от модели. Используется резервный ответ."
