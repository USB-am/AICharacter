# Live Companion

Live Companion — модульный FastAPI-сервис живого AI-собеседника с памятью, настроением, новостным контекстом и адаптацией стиля общения.

## Быстрый старт

```bash
cp .env.example .env
docker compose up --build -d
```

API: `http://localhost:8000`  
Метрики: `http://localhost:8000/metrics`  
Health: `http://localhost:8000/healthz`  
WebSocket: `ws://localhost:8000/api/v1/ws/chat/{session_id}`

Для OpenRouter задайте `OPENAI_BASE_URL=https://openrouter.ai/api/v1` и укажите соответствующий model ID в `OPENAI_MODEL`. Для OpenAI используйте `https://api.openai.com/v1`.

## Чат

При открытии главной страницы клиент загружает персонажа, создаёт беседу и подключается к `ws://localhost:8000/api/v1/ws/chat/{conversation_id}`. Сообщение пользователя сохраняется до вызова модели, ответ — после завершения стриминга. Историю можно получить через `GET /api/v1/chat/conversations/{conversation_id}/messages`.

## Основные команды

```bash
docker compose logs -f api
docker compose exec api alembic upgrade head
docker compose exec api python -m app.scripts.create_character --name "Алекс" --city "Екатеринбург"
docker compose exec db psql -U companion -d companion
```

## Тестирование

```bash
cd backend
PYTHONPATH=. python -m pytest ../tests/unit -q
python -m compileall -q app migrations
```
