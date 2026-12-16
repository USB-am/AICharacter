from contextlib import asynccontextmanager
import time

import httpx
import redis.asyncio as redis
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sqlalchemy import text

from app.api.router import api_router
from app.config import get_settings
from app.database import async_session
from app.frontend.routes import mount_frontend


HTTP_REQUESTS = Counter("http_requests_total", "HTTP requests", ["method", "path", "status"])
HTTP_LATENCY = Histogram("http_request_duration_seconds", "HTTP request duration", ["method", "path"])
LLM_REQUESTS = Counter("llm_requests_total", "LLM requests", ["model", "status"])
LLM_TOKENS = Counter("llm_tokens_total", "LLM tokens", ["model", "type"])
LLM_COST = Counter("llm_cost_usd_total", "LLM cost", ["model"])
MOOD_UPDATES = Counter("mood_updates_total", "Mood updates", ["trigger"])
MEMORY_RETRIEVALS = Counter("memory_retrievals_total", "Memory retrievals", ["source"])
WS_CONNECTIONS = Counter("ws_connections_active", "Active WebSocket connections")


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Live Companion", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
    app.include_router(api_router)
    mount_frontend(app)

    @app.middleware("http")
    async def log_request(request, call_next):
        started = time.perf_counter()
        response = await call_next(request)
        latency = time.perf_counter() - started
        HTTP_REQUESTS.labels(request.method, request.url.path, str(response.status_code)).inc()
        HTTP_LATENCY.labels(request.method, request.url.path).observe(latency)
        return response

    @app.get("/healthz", tags=["system"])
    async def healthz():
        settings = get_settings()
        checks = {}
        status = "healthy"

        started = time.perf_counter()
        try:
            async with async_session() as session:
                await session.execute(text("SELECT 1"))
            checks["database"] = {"status": "up", "latency_ms": int((time.perf_counter() - started) * 1000)}
        except Exception:
            checks["database"] = {"status": "down", "latency_ms": int((time.perf_counter() - started) * 1000)}
            status = "degraded"

        started = time.perf_counter()
        try:
            client = redis.from_url(settings.redis_url, decode_responses=True)
            await client.ping()
            await client.aclose()
            checks["redis"] = {"status": "up", "latency_ms": int((time.perf_counter() - started) * 1000)}
        except Exception:
            checks["redis"] = {"status": "down", "latency_ms": int((time.perf_counter() - started) * 1000)}
            status = "degraded"

        started = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=2) as client:
                response = await client.get(f"http://{settings.chroma_host}:{settings.chroma_port}/api/v2/heartbeat")
                response.raise_for_status()
            checks["chroma"] = {"status": "up", "latency_ms": int((time.perf_counter() - started) * 1000)}
        except Exception:
            checks["chroma"] = {"status": "down", "latency_ms": int((time.perf_counter() - started) * 1000)}
            status = "degraded"

        started = time.perf_counter()
        checks["openai"] = {
            "status": "up" if settings.openai_api_key else "not_configured",
            "latency_ms": int((time.perf_counter() - started) * 1000),
        }
        if not settings.openai_api_key and status == "healthy":
            status = "degraded"

        if status == "healthy":
            status = "healthy"
        return {"status": status, "checks": checks}

    @app.get("/metrics", include_in_schema=False)
    async def metrics():
        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

    return app


app = create_app()
