"""Initial Live Companion schema

Revision ID: 0001_initial_schema
Revises:
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "characters",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("bio", sa.Text(), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("locale", sa.String(length=20), nullable=False),
        sa.Column("traits", postgresql.JSONB(), nullable=False),
        sa.Column("baseline_mood", postgresql.JSONB(), nullable=False),
        sa.Column("friends", postgresql.JSONB(), nullable=False),
        sa.Column("adaptation_params", postgresql.JSONB(), nullable=False),
        sa.Column("prompt_version", sa.Integer(), nullable=False),
    )
    op.create_table(
        "conversations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("character_id", sa.Integer(), sa.ForeignKey("characters.id"), nullable=False),
        sa.Column("user_id", sa.String(length=100)),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("summary", sa.Text()),
        sa.Column("message_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_summarized_at", sa.DateTime(timezone=True)),
    )
    op.create_table(
        "messages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("conversation_id", sa.Integer(), sa.ForeignKey("conversations.id"), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("mood_snapshot", postgresql.JSONB()),
        sa.Column("tokens_used", sa.Integer()),
    )
    op.create_table(
        "mood_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("character_id", sa.Integer(), nullable=False),
        sa.Column("source", sa.String(length=50), nullable=False),
        sa.Column("delta_valence", sa.Float(), nullable=False),
        sa.Column("delta_arousal", sa.Float(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "mood_states",
        sa.Column("character_id", sa.Integer(), primary_key=True),
        sa.Column("valence", sa.Float(), nullable=False),
        sa.Column("arousal", sa.Float(), nullable=False),
        sa.Column("triggers", postgresql.JSONB(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "memory_entries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("character_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.String(length=100)),
        sa.Column("type", sa.String(length=50), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding_id", sa.String(length=100)),
        sa.Column("importance", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("metadata", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
    )
    op.create_table(
        "news_cache",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("source", sa.String(length=200), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True)),
        sa.Column("fetched_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("sentiment", sa.String(length=10), nullable=False),
        sa.Column("tags", postgresql.JSONB(), nullable=False),
    )
    op.create_table(
        "adaptation_states",
        sa.Column("character_id", sa.Integer(), primary_key=True),
        sa.Column("params", postgresql.JSONB(), nullable=False),
        sa.Column("feedback_history", postgresql.JSONB(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_table(
        "llm_usage",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.String(length=100)),
        sa.Column("conversation_id", sa.Integer()),
        sa.Column("model", sa.String(length=100), nullable=False),
        sa.Column("prompt_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("completion_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("cost_usd", sa.Float(), nullable=False, server_default="0"),
        sa.Column("latency_ms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("status", sa.String(length=20), nullable=False),
    )

    op.create_index("ix_conversations_character_id", "conversations", ["character_id"])
    op.create_index("ix_messages_conversation_id", "messages", ["conversation_id"])
    op.create_index("ix_mood_events_character_id", "mood_events", ["character_id"])
    op.create_index("ix_memory_entries_character_id", "memory_entries", ["character_id"])
    op.create_index("ix_news_cache_city", "news_cache", ["city"])
    op.create_index("ix_llm_usage_created_at", "llm_usage", ["created_at"])

    characters = sa.table(
        "characters",
        sa.column("name", sa.String()),
        sa.column("bio", sa.Text()),
        sa.column("city", sa.String()),
        sa.column("country", sa.String()),
        sa.column("locale", sa.String()),
        sa.column("traits", postgresql.JSONB()),
        sa.column("baseline_mood", postgresql.JSONB()),
        sa.column("friends", postgresql.JSONB()),
        sa.column("adaptation_params", postgresql.JSONB()),
        sa.column("prompt_version", sa.Integer()),
    )
    bind = op.get_bind()
    exists = bind.execute(sa.select(sa.literal(1)).select_from(characters).where(characters.c.name == "Алекс")).first()
    if not exists:
        op.bulk_insert(characters, [{
            "name": "Алекс",
            "bio": "Теплый и любознательный собеседник из Екатеринбурга.",
            "city": "Екатеринбург",
            "country": "Россия",
            "locale": "ru-RU",
            "traits": {"humor": 0.7, "introversion": 0.4, "curiosity": 0.8},
            "baseline_mood": {"valence": 0.2, "arousal": 0.6},
            "friends": [{"name": "Макс", "relation": "друг детства", "bio": "", "current_situation": ""}],
            "adaptation_params": {"initiative": 0.5, "humor": 0.5, "formality": 0.5, "length": 0.5},
            "prompt_version": 1,
        }])


def downgrade():
    for table in ("llm_usage", "adaptation_states", "news_cache", "memory_entries", "mood_states",
                   "mood_events", "messages", "conversations", "characters"):
        op.drop_table(table)
